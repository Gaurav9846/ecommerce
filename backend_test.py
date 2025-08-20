import requests
import sys
import json
from datetime import datetime

class TechStoreAPITester:
    def __init__(self, base_url="https://tech-store-26.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_id = None
        self.test_product_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, use_admin=False):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
            
        if use_admin and self.admin_token:
            test_headers['Authorization'] = f'Bearer {self.admin_token}'
        elif self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_products_endpoint(self):
        """Test products endpoint"""
        success, response = self.run_test(
            "Get All Products",
            "GET",
            "products",
            200
        )
        if success and isinstance(response, list):
            print(f"   Found {len(response)} products")
            if len(response) > 0:
                self.test_product_id = response[0]['id']
                print(f"   Sample product: {response[0]['name']}")
        return success

    def test_categories_endpoint(self):
        """Test categories endpoint"""
        success, response = self.run_test(
            "Get Categories",
            "GET",
            "categories",
            200
        )
        if success and isinstance(response, list):
            print(f"   Found {len(response)} categories")
        return success

    def test_product_search(self):
        """Test product search functionality"""
        success, response = self.run_test(
            "Search Products (iPhone)",
            "GET",
            "products?search=iPhone",
            200
        )
        if success:
            print(f"   Search returned {len(response)} results")
        return success

    def test_product_filter(self):
        """Test product filtering by category"""
        success, response = self.run_test(
            "Filter Products (smartphones)",
            "GET",
            "products?category=smartphones",
            200
        )
        if success:
            print(f"   Filter returned {len(response)} results")
        return success

    def test_user_registration(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_user = {
            "email": f"test_user_{timestamp}@techstore.com",
            "password": "TestPass123!",
            "full_name": f"Test User {timestamp}"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_user
        )
        
        if success and 'id' in response:
            self.test_user_id = response['id']
            print(f"   Created user: {response['full_name']}")
            # Store credentials for login test
            self.test_email = test_user['email']
            self.test_password = test_user['password']
        
        return success

    def test_user_login(self):
        """Test user login"""
        if not hasattr(self, 'test_email'):
            print("❌ Skipping login test - no test user created")
            return False
            
        login_data = {
            "email": self.test_email,
            "password": self.test_password
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   Login successful, token received")
        
        return success

    def test_admin_login(self):
        """Test admin login"""
        admin_data = {
            "email": "admin@techstore.com",
            "password": "admin123"
        }
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data=admin_data
        )
        
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   Admin login successful")
        
        return success

    def test_get_current_user(self):
        """Test get current user info"""
        if not self.token:
            print("❌ Skipping current user test - no token available")
            return False
            
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        
        if success and 'email' in response:
            print(f"   Current user: {response['full_name']}")
        
        return success

    def test_cart_operations(self):
        """Test cart operations"""
        if not self.token:
            print("❌ Skipping cart tests - no token available")
            return False
            
        if not self.test_product_id:
            print("❌ Skipping cart tests - no product ID available")
            return False

        # Get cart (should create empty cart)
        success1, response1 = self.run_test(
            "Get Cart",
            "GET",
            "cart",
            200
        )
        
        # Add item to cart
        success2, response2 = self.run_test(
            "Add to Cart",
            "POST",
            f"cart/add?product_id={self.test_product_id}&quantity=2",
            200
        )
        
        # Get cart again to verify item was added
        success3, response3 = self.run_test(
            "Get Cart After Adding Item",
            "GET",
            "cart",
            200
        )
        
        if success3 and 'items' in response3:
            print(f"   Cart has {len(response3['items'])} items")
        
        # Update cart item
        success4, response4 = self.run_test(
            "Update Cart Item",
            "PUT",
            f"cart/update?product_id={self.test_product_id}&quantity=3",
            200
        )
        
        return all([success1, success2, success3, success4])

    def test_order_creation(self):
        """Test order creation"""
        if not self.token:
            print("❌ Skipping order test - no token available")
            return False
            
        shipping_address = {
            "street": "123 Test Street",
            "city": "Kathmandu",
            "postal_code": "44600",
            "country": "Nepal"
        }
        
        success, response = self.run_test(
            "Create Order",
            "POST",
            "orders",
            200,
            data={"shipping_address": shipping_address}
        )
        
        if success and 'id' in response:
            print(f"   Order created with ID: {response['id']}")
            print(f"   Total amount: Rs. {response['total_amount']}")
        
        return success

    def test_get_orders(self):
        """Test get user orders"""
        if not self.token:
            print("❌ Skipping get orders test - no token available")
            return False
            
        success, response = self.run_test(
            "Get User Orders",
            "GET",
            "orders",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   User has {len(response)} orders")
        
        return success

    def test_individual_product(self):
        """Test getting individual product"""
        if not self.test_product_id:
            print("❌ Skipping individual product test - no product ID available")
            return False
            
        success, response = self.run_test(
            "Get Individual Product",
            "GET",
            f"products/{self.test_product_id}",
            200
        )
        
        if success and 'name' in response:
            print(f"   Product: {response['name']} - Rs. {response['price']}")
        
        return success

def main():
    print("🚀 Starting TechStore API Tests")
    print("=" * 50)
    
    tester = TechStoreAPITester()
    
    # Test sequence
    tests = [
        ("Products Endpoint", tester.test_products_endpoint),
        ("Categories Endpoint", tester.test_categories_endpoint),
        ("Product Search", tester.test_product_search),
        ("Product Filter", tester.test_product_filter),
        ("Individual Product", tester.test_individual_product),
        ("User Registration", tester.test_user_registration),
        ("User Login", tester.test_user_login),
        ("Admin Login", tester.test_admin_login),
        ("Get Current User", tester.test_get_current_user),
        ("Cart Operations", tester.test_cart_operations),
        ("Order Creation", tester.test_order_creation),
        ("Get Orders", tester.test_get_orders),
    ]
    
    print(f"\n📋 Running {len(tests)} test suites...")
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            test_func()
        except Exception as e:
            print(f"❌ Test suite failed with exception: {str(e)}")
    
    # Print final results
    print(f"\n{'='*50}")
    print(f"📊 FINAL RESULTS")
    print(f"{'='*50}")
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Tests failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run*100):.1f}%" if tester.tests_run > 0 else "0%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())