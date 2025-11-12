"""
Core Minecraft Username Sniper
"""
import time
import requests
import asyncio
import aiohttp
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from .logger import Logger

class MinecraftSniper:
    """Main sniper class"""
    
    def __init__(self, access_token, config, logger=None):
        self.token = access_token
        self.config = config
        self.logger = logger or Logger()
        
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "User-Agent": "MinecraftLauncher/2.0"
        }
        
        self.base_url = "https://api.minecraftservices.com"
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def check_name_availability(self, username):
        """Check if username is available"""
        try:
            response = self.session.get(
                f"{self.base_url}/minecraft/profile/name/{username}/available",
                timeout=self.config['network']['timeout']
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("status") == "AVAILABLE"
            return False
        except Exception as e:
            self.logger.error(f"Error checking availability: {e}")
            return False
    
    def can_change_name(self):
        """Check if account can change name"""
        try:
            response = self.session.get(
                f"{self.base_url}/minecraft/profile/namechange",
                timeout=self.config['network']['timeout']
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("nameChangeAllowed", False)
            return False
        except Exception as e:
            self.logger.error(f"Error checking name change status: {e}")
            return False
    
    def change_name(self, new_name):
        """Attempt to change username"""
        try:
            response = self.session.put(
                f"{self.base_url}/minecraft/profile/name/{new_name}",
                timeout=self.config['network']['timeout']
            )
            return response
        except Exception as e:
            self.logger.error(f"Error changing name: {e}")
            return None
    
    async def async_change_name(self, session, new_name):
        """Async version of name change"""
        try:
            async with session.put(
                f"{self.base_url}/minecraft/profile/name/{new_name}",
                headers=self.headers,
                timeout=aiohttp.ClientTimeout(total=self.config['network']['timeout'])
            ) as response:
                return await response.json(), response.status
        except Exception as e:
            return None, 0
    
    def snipe_sync(self, target_name, drop_time):
        """Synchronous sniping method"""
        
        self.logger.info(f"Target: {target_name}")
        self.logger.info(f"Drop time: {datetime.fromtimestamp(drop_time)}")
        
        # Wait until drop time
        current_time = time.time()
        early_offset = self.config['sniper']['early_offset_seconds']
        attempt_time = drop_time - early_offset
        
        wait_time = attempt_time - current_time
        
        if wait_time > 60:
            self.logger.info(f"Waiting {wait_time:.0f} seconds...")
            time.sleep(wait_time - 60)
        
        # Precise waiting
        while time.time() < attempt_time:
            time.sleep(0.001)
        
        self.logger.warning("Starting snipe attempts!")
        
        # Attempt loop
        max_attempts = self.config['sniper']['max_attempts']
        delay = self.config['sniper']['attempt_delay_ms'] / 1000
        
        for attempt in range(max_attempts):
            start_time = time.time()
            response = self.change_name(target_name)
            latency = (time.time() - start_time) * 1000
            
            if response:
                status = response.status_code
                
                if status == 200:
                    self.logger.success(f"SUCCESS! Claimed '{target_name}'")
                    return True
                elif status == 429:
                    self.logger.warning(f"Rate limited (attempt {attempt+1}, {latency:.0f}ms)")
                elif status == 400:
                    self.logger.error(f"Name unavailable (attempt {attempt+1}, {latency:.0f}ms)")
                elif status == 403:
                    self.logger.error(f"Forbidden - check account status")
                    return False
                else:
                    self.logger.warning(f"Status {status} (attempt {attempt+1}, {latency:.0f}ms)")
            
            time.sleep(delay)
        
        self.logger.error(f"Failed to claim '{target_name}'")
        return False
    
    async def snipe_async(self, target_name, drop_time):
        """Asynchronous sniping method (faster)"""
        
        self.logger.info(f"Target: {target_name}")
        self.logger.info(f"Drop time: {datetime.fromtimestamp(drop_time)}")
        
        # Wait until drop time
        current_time = time.time()
        early_offset = self.config['sniper']['early_offset_seconds']
        attempt_time = drop_time - early_offset
        wait_time = attempt_time - current_time
        
        if wait_time > 0:
            self.logger.info(f"Waiting {wait_time:.0f} seconds...")
            await asyncio.sleep(max(0, wait_time - 1))
        
        # Precise waiting
        while time.time() < attempt_time:
            await asyncio.sleep(0.001)
        
        self.logger.warning("Starting async snipe attempts!")
        
        # Create async session
        async with aiohttp.ClientSession() as session:
            tasks = []
            num_requests = self.config['sniper']['thread_count']
            
            # Fire multiple simultaneous requests
            for i in range(num_requests):
                task = self.async_change_name(session, target_name)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks)
            
            # Check results
            for i, (data, status) in enumerate(results):
                if status == 200:
                    self.logger.success(f"SUCCESS! Claimed '{target_name}' (request {i+1})")
                    return True
            
            self.logger.error(f"Failed to claim '{target_name}'")
            return False
    
    def snipe(self, target_name, drop_time, use_async=True):
        """Main snipe method"""
        
        # Pre-checks
        if not self.can_change_name():
            self.logger.error("Account cannot change name yet!")
            return False
        
        if self.check_name_availability(target_name):
            self.logger.info(f"'{target_name}' is currently available")
        else:
            self.logger.warning(f"'{target_name}' appears taken - continuing anyway")
        
        # Execute snipe
        if use_async:
            return asyncio.run(self.snipe_async(target_name, drop_time))
        else:
            return self.snipe_sync(target_name, drop_time)