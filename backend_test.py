import requests
import sys
from datetime import datetime, timedelta
import json

class SnapCellAPITester:
    def __init__(self, base_url="https://c37a767f-d1d0-4912-be63-edd153896de0.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_client_cpf = "12345678901"
        self.test_client_data = None
        self.test_service_data = None
        self.test_promotion_data = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health endpoint"""
        return self.run_test("Health Check", "GET", "api/health", 200)

    def test_admin_login(self):
        """Test admin login with CPF 00000000000"""
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "api/auth/login",
            404,  # Should fail because admin CPF doesn't exist in database
            data={"cpf": "00000000000"}
        )
        # This is expected to fail since admin login is handled in frontend
        print("   Note: Admin login is handled in frontend, not backend")
        return True, {}

    def test_create_client(self):
        """Create a test client"""
        client_data = {
            "nome": "João Silva",
            "cpf": self.test_client_cpf,
            "telefone": "(11) 99999-9999",
            "email": "joao@email.com"
        }
        
        success, response = self.run_test(
            "Create Client",
            "POST",
            "api/admin/cliente",
            200,
            data=client_data
        )
        
        if success:
            self.test_client_data = response
            print(f"   Created client with ID: {response.get('id')}")
        
        return success, response

    def test_client_login(self):
        """Test client login"""
        if not self.test_client_data:
            print("❌ Cannot test client login - no test client created")
            return False, {}
            
        success, response = self.run_test(
            "Client Login",
            "POST",
            "api/auth/login",
            200,
            data={"cpf": self.test_client_cpf}
        )
        return success, response

    def test_get_client(self):
        """Test getting client data"""
        if not self.test_client_data:
            print("❌ Cannot test get client - no test client created")
            return False, {}
            
        success, response = self.run_test(
            "Get Client",
            "GET",
            f"api/cliente/{self.test_client_cpf}",
            200
        )
        return success, response

    def test_create_service(self):
        """Create a test service"""
        if not self.test_client_data:
            print("❌ Cannot test create service - no test client created")
            return False, {}

        # Calculate dates
        today = datetime.now()
        warranty_end = today + timedelta(days=365)
        insurance_end = today + timedelta(days=180)
        
        service_data = {
            "cliente_cpf": self.test_client_cpf,
            "nome_aparelho": "iPhone 14",
            "imei": "123456789012345",
            "cor": "Preto",
            "tipo_servico": "Troca de tela",
            "data_servico": today.strftime("%Y-%m-%d"),
            "data_fim_garantia": warranty_end.strftime("%Y-%m-%d"),
            "valor_servico": 299.99,
            "tem_seguro": True,
            "data_fim_seguro": insurance_end.strftime("%Y-%m-%d"),
            "valor_seguro": 49.99
        }
        
        success, response = self.run_test(
            "Create Service",
            "POST",
            "api/admin/servico",
            200,
            data=service_data
        )
        
        if success:
            self.test_service_data = response
            print(f"   Created service with ID: {response.get('id')}")
        
        return success, response

    def test_get_client_services(self):
        """Test getting client services"""
        if not self.test_client_data:
            print("❌ Cannot test get client services - no test client created")
            return False, {}
            
        success, response = self.run_test(
            "Get Client Services",
            "GET",
            f"api/cliente/{self.test_client_cpf}/servicos",
            200
        )
        
        if success and isinstance(response, list) and len(response) > 0:
            print(f"   Found {len(response)} services")
            # Check if insurance days calculation is working
            service = response[0]
            if 'dias_seguro_restantes' in service:
                print(f"   Insurance days remaining: {service['dias_seguro_restantes']}")
        
        return success, response

    def test_create_promotion(self):
        """Create a test promotion"""
        # Calculate validity date
        validity_date = datetime.now() + timedelta(days=30)
        
        promotion_data = {
            "titulo": "Desconto 20% em capas",
            "descricao": "Aproveite nossa promoção especial em capas para celular",
            "desconto": "20%",
            "data_validade": validity_date.strftime("%Y-%m-%d"),
            "ativa": True
        }
        
        success, response = self.run_test(
            "Create Promotion",
            "POST",
            "api/admin/promocao",
            200,
            data=promotion_data
        )
        
        if success:
            self.test_promotion_data = response
            print(f"   Created promotion with ID: {response.get('id')}")
        
        return success, response

    def test_get_promotions(self):
        """Test getting active promotions"""
        success, response = self.run_test(
            "Get Promotions",
            "GET",
            "api/promocoes",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} active promotions")
        
        return success, response

    def test_get_all_clients_admin(self):
        """Test admin endpoint to get all clients"""
        success, response = self.run_test(
            "Get All Clients (Admin)",
            "GET",
            "api/admin/clientes",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} clients")
        
        return success, response

    def test_get_all_services_admin(self):
        """Test admin endpoint to get all services"""
        success, response = self.run_test(
            "Get All Services (Admin)",
            "GET",
            "api/admin/servicos",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} services")
        
        return success, response

    def test_delete_promotion(self):
        """Test deleting a promotion"""
        if not self.test_promotion_data:
            print("❌ Cannot test delete promotion - no test promotion created")
            return False, {}
            
        promotion_id = self.test_promotion_data.get('id')
        if not promotion_id:
            print("❌ Cannot test delete promotion - no promotion ID")
            return False, {}
            
        success, response = self.run_test(
            "Delete Promotion",
            "DELETE",
            f"api/admin/promocao/{promotion_id}",
            200
        )
        return success, response

    def test_invalid_cpf_login(self):
        """Test login with invalid CPF"""
        success, response = self.run_test(
            "Invalid CPF Login",
            "POST",
            "api/auth/login",
            400,
            data={"cpf": "123"}
        )
        return success, response

    def test_nonexistent_client_login(self):
        """Test login with non-existent CPF"""
        success, response = self.run_test(
            "Non-existent Client Login",
            "POST",
            "api/auth/login",
            404,
            data={"cpf": "99999999999"}
        )
        return success, response

def main():
    print("🚀 Starting Snap Cell Store API Tests")
    print("=" * 50)
    
    tester = SnapCellAPITester()
    
    # Test sequence
    tests = [
        tester.test_health_check,
        tester.test_admin_login,
        tester.test_invalid_cpf_login,
        tester.test_nonexistent_client_login,
        tester.test_create_client,
        tester.test_client_login,
        tester.test_get_client,
        tester.test_create_service,
        tester.test_get_client_services,
        tester.test_create_promotion,
        tester.test_get_promotions,
        tester.test_get_all_clients_admin,
        tester.test_get_all_services_admin,
        tester.test_delete_promotion,
    ]
    
    print(f"\n📋 Running {len(tests)} tests...")
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with exception: {str(e)}")
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())