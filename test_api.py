"""
Quick test script for API endpoints.
Tests basic functionality without pytest.
"""

import asyncio
import httpx
from app.schemas.auth import LoginRequest


class APITester:
    """Simple API tester for quick validation"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.access_token = None
    
    async def test_health_check(self):
        """Test health check endpoint"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/health")
            print(f"✓ Health Check: {response.status_code}")
            print(f"  Response: {response.json()}")
    
    async def test_login(self):
        """Test login endpoint"""
        login_data = {
            "email": "admin@example.com",
            "password": "admin123456"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/login",
                json=login_data
            )
            print(f"✓ Login: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                print(f"  Token obtained: {self.access_token[:20]}...")
                return True
        return False
    
    async def test_get_current_user(self):
        """Test get current user endpoint"""
        if not self.access_token:
            print("✗ Skipping - No access token")
            return
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/users/me",
                headers=headers
            )
            print(f"✓ Get Current User: {response.status_code}")
            print(f"  Response: {response.json()}")
    
    async def test_list_roles(self):
        """Test list roles endpoint"""
        if not self.access_token:
            print("✗ Skipping - No access token")
            return
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/roles",
                headers=headers
            )
            print(f"✓ List Roles: {response.status_code}")
            print(f"  Response: {response.json()}")
    
    async def test_list_users(self):
        """Test list users endpoint"""
        if not self.access_token:
            print("✗ Skipping - No access token")
            return
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/users",
                headers=headers
            )
            print(f"✓ List Users: {response.status_code}")
            print(f"  Response: {response.json()}")
    
    async def run_all_tests(self):
        """Run all tests"""
        print("=" * 50)
        print("API Endpoint Tests")
        print("=" * 50)
        
        try:
            await self.test_health_check()
            print()
            
            if await self.test_login():
                print()
                await self.test_get_current_user()
                print()
                await self.test_list_roles()
                print()
                await self.test_list_users()
            
            print()
            print("=" * 50)
            print("All tests completed!")
            print("=" * 50)
        
        except Exception as e:
            print(f"✗ Error: {str(e)}")


async def main():
    """Main test runner"""
    tester = APITester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
