"""
Minecraft/Microsoft Authentication Module
Using Device Code Flow (no redirect URI hassles)
"""
import requests
import json
import time
import webbrowser
from datetime import datetime, timedelta


class MinecraftAuth:
    """Handle full Minecraft authentication using device code flow"""
    
    def __init__(self, client_id="00000000402b5328", redirect_uri=None):
        """
        Initialize authenticator
        
        Args:
            client_id: Azure app client ID (default is Microsoft's public Xbox client)
            redirect_uri: Not used in device code flow, kept for compatibility
        """
        self.client_id = client_id
        self.token_data = None
    
    def get_microsoft_token_device_flow(self):
        """
        Step 1: Get Microsoft access token via Device Code Flow
        This method doesn't require a redirect URI or local server
        """
        
        print("\n" + "="*60)
        print("  MICROSOFT AUTHENTICATION (Device Code Flow)")
        print("="*60)
        
        # Request device code from Microsoft
        device_code_url = "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode"
        
        try:
            response = requests.post(
                device_code_url,
                data={
                    "client_id": self.client_id,
                    "scope": "XboxLive.signin offline_access"
                },
                timeout=10
            )
            
            device_data = response.json()
            
            if "error" in device_data:
                raise Exception(f"Device code request failed: {device_data.get('error_description', device_data.get('error'))}")
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error requesting device code: {e}")
        
        # Display authentication instructions to user
        print("\n" + "-"*60)
        print("  AUTHENTICATION REQUIRED")
        print("-"*60)
        print(f"\n1. Go to: {device_data['verification_uri']}")
        print(f"2. Enter this code: {device_data['user_code']}")
        print(f"\n   Code expires in {device_data['expires_in'] // 60} minutes")
        print("-"*60)
        
        # Automatically open browser to login page
        print("\n[*] Opening browser automatically...")
        try:
            webbrowser.open(device_data['verification_uri'])
            print("[*] Browser opened - please enter the code shown above")
        except:
            print("[!] Could not open browser automatically")
            print(f"[*] Please manually go to: {device_data['verification_uri']}")
        
        print("\n[*] Waiting for you to authenticate...")
        
        # Poll Microsoft's token endpoint until user completes authentication
        token_url = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"
        interval = device_data.get('interval', 5)
        expires_at = time.time() + device_data['expires_in']
        
        while time.time() < expires_at:
            time.sleep(interval)
            
            try:
                token_response = requests.post(
                    token_url,
                    data={
                        "client_id": self.client_id,
                        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                        "device_code": device_data['device_code']
                    },
                    timeout=10
                )
                
                token_data = token_response.json()
                
                # Success - user has authenticated
                if "access_token" in token_data:
                    print("\n[+] ✓ Authentication successful!")
                    return token_data
                
                # Still waiting for user to authenticate
                elif token_data.get("error") == "authorization_pending":
                    print(".", end="", flush=True)
                    continue
                
                # Microsoft wants us to slow down polling
                elif token_data.get("error") == "slow_down":
                    interval += 5
                    continue
                
                # User denied or other error
                elif token_data.get("error") == "authorization_declined":
                    raise Exception("Authentication was declined by user")
                
                elif token_data.get("error") == "expired_token":
                    raise Exception("Authentication code expired - please try again")
                
                else:
                    raise Exception(f"Token error: {token_data.get('error_description', token_data.get('error'))}")
                    
            except requests.exceptions.RequestException as e:
                print(f"\n[!] Network error during polling: {e}")
                continue
        
        raise Exception("Authentication timed out - code expired")
    
    def authenticate_xbox(self, ms_token):
        """
        Step 2: Authenticate with Xbox Live
        
        Args:
            ms_token: Microsoft access token
            
        Returns:
            Tuple of (xbox_token, user_hash)
        """
        print("\n[*] Authenticating with Xbox Live...")
        
        try:
            response = requests.post(
                "https://user.auth.xboxlive.com/user/authenticate",
                json={
                    "Properties": {
                        "AuthMethod": "RPS",
                        "SiteName": "user.auth.xboxlive.com",
                        "RpsTicket": f"d={ms_token}"
                    },
                    "RelyingParty": "http://auth.xboxlive.com",
                    "TokenType": "JWT"
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            data = response.json()
            
            if "Token" not in data:
                raise Exception(f"Xbox auth failed: {data}")
            
            print("[+] ✓ Xbox Live authenticated")
            return data["Token"], data["DisplayClaims"]["xui"][0]["uhs"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during Xbox auth: {e}")
        except KeyError as e:
            raise Exception(f"Unexpected Xbox auth response format: {e}")
    
    def authenticate_xsts(self, xbox_token):
        """
        Step 3: Get XSTS (Xbox Secure Token Service) token
        
        Args:
            xbox_token: Xbox Live token from previous step
            
        Returns:
            XSTS token string
        """
        print("[*] Getting XSTS token...")
        
        try:
            response = requests.post(
                "https://xsts.auth.xboxlive.com/xsts/authorize",
                json={
                    "Properties": {
                        "SandboxId": "RETAIL",
                        "UserTokens": [xbox_token]
                    },
                    "RelyingParty": "rp://api.minecraftservices.com/",
                    "TokenType": "JWT"
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            data = response.json()
            
            # Handle XSTS errors
            if "XErr" in data:
                error_code = data["XErr"]
                error_messages = {
                    2148916233: "This Microsoft account doesn't own Minecraft! Purchase Minecraft Java Edition first.",
                    2148916235: "Xbox Live is not available in your country/region",
                    2148916236: "The account needs adult verification (South Korea)",
                    2148916237: "The account needs adult verification",
                    2148916238: "The account is a child and must be added to a family"
                }
                error_msg = error_messages.get(error_code, f"Unknown XSTS error code: {error_code}")
                raise Exception(f"XSTS Error {error_code}: {error_msg}")
            
            if "Token" not in data:
                raise Exception(f"XSTS auth failed: {data}")
            
            print("[+] ✓ XSTS token received")
            return data["Token"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during XSTS auth: {e}")
    
    def authenticate_minecraft(self, xsts_token, user_hash):
        """
        Step 4: Get Minecraft access token
        
        Args:
            xsts_token: XSTS token from previous step
            user_hash: User hash from Xbox authentication
            
        Returns:
            Minecraft access token
        """
        print("[*] Authenticating with Minecraft services...")
        
        try:
            response = requests.post(
                "https://api.minecraftservices.com/authentication/login_with_xbox",
                json={
                    "identityToken": f"XBL3.0 x={user_hash};{xsts_token}"
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            data = response.json()
            
            if "access_token" not in data:
                error_msg = data.get('errorMessage', 'Unknown error')
                raise Exception(f"Minecraft auth failed: {error_msg}")
            
            print("[+] ✓ Minecraft authenticated")
            return data["access_token"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during Minecraft auth: {e}")
    
    def get_profile(self, mc_token):
        """
        Get Minecraft profile information (username, UUID, etc.)
        
        Args:
            mc_token: Minecraft access token
            
        Returns:
            Profile dictionary or None if profile doesn't exist
        """
        print("[*] Fetching Minecraft profile...")
        
        try:
            response = requests.get(
                "https://api.minecraftservices.com/minecraft/profile",
                headers={"Authorization": f"Bearer {mc_token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                profile = response.json()
                print("[+] ✓ Profile retrieved")
                return profile
            
            elif response.status_code == 404:
                raise Exception("This Microsoft account doesn't own Minecraft Java Edition!")
            
            else:
                print(f"[!] Warning: Could not fetch profile (HTTP {response.status_code})")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"[!] Network error fetching profile: {e}")
            return None
    
    def full_authenticate(self):
        """
        Complete authentication flow from start to finish
        
        Returns:
            Minecraft access token
            
        Raises:
            Exception: If any step of authentication fails
        """
        
        try:
            # Step 1: Get Microsoft token using device code flow
            ms_data = self.get_microsoft_token_device_flow()
            ms_token = ms_data["access_token"]
            
            # Step 2: Authenticate with Xbox Live
            xbox_token, user_hash = self.authenticate_xbox(ms_token)
            
            # Step 3: Get XSTS token
            xsts_token = self.authenticate_xsts(xbox_token)
            
            # Step 4: Get Minecraft access token
            mc_token = self.authenticate_minecraft(xsts_token, user_hash)
            
            # Step 5: Get player profile
            profile = self.get_profile(mc_token)
            
            # Display success message
            if profile:
                print("\n" + "="*60)
                print(f"  ✓ Successfully logged in!")
                print(f"  Username: {profile.get('name', 'Unknown')}")
                print(f"  UUID: {profile.get('id', 'Unknown')}")
                print("="*60 + "\n")
            
            # Store token data for later use
            self.token_data = {
                "access_token": mc_token,
                "refresh_token": ms_data.get("refresh_token"),
                "expires_at": datetime.now() + timedelta(seconds=ms_data.get("expires_in", 3600)),
                "profile": profile
            }
            
            return mc_token
            
        except Exception as e:
            print(f"\n[!] Authentication failed: {e}")
            raise
    
    def save_token(self, filepath="token.json"):
        """
        Save authentication token to file for reuse
        
        Args:
            filepath: Path to save token file
        """
        if not self.token_data:
            print("[!] No token data to save")
            return
        
        try:
            with open(filepath, 'w') as f:
                # Convert datetime to ISO format string for JSON serialization
                data = self.token_data.copy()
                data['expires_at'] = data['expires_at'].isoformat()
                json.dump(data, f, indent=2)
            
            print(f"[+] Token saved to {filepath}")
            
        except Exception as e:
            print(f"[!] Error saving token: {e}")
    
    def load_token(self, filepath="token.json"):
        """
        Load authentication token from file
        
        Args:
            filepath: Path to token file
            
        Returns:
            Access token string if valid, None if expired or not found
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Convert ISO format string back to datetime
            data['expires_at'] = datetime.fromisoformat(data['expires_at'])
            
            # Check if token has expired
            if datetime.now() >= data['expires_at']:
                print("[!] Saved token has expired")
                return None
            
            # Token is still valid
            self.token_data = data
            username = data.get('profile', {}).get('name', 'Unknown')
            print(f"[+] Loaded valid token for: {username}")
            
            return data['access_token']
            
        except FileNotFoundError:
            # No saved token file exists
            return None
        
        except json.JSONDecodeError:
            print("[!] Corrupted token file")
            return None
        
        except Exception as e:
            print(f"[!] Error loading token: {e}")
            return None