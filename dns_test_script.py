#!/usr/bin/env python3
"""
DNS Server Test Script - Task 6.2C
SIT202 - Computer Networks and Communication
Student: Michael Pappas

Automated test script to demonstrate DNS server functionality.
"""

import socket
import struct
import random
import time

class DNSTestClient:
    """Simplified DNS client for testing"""
    def __init__(self, server_host='localhost', server_port=53):
        self.server_host = server_host
        self.server_port = server_port
        self.socket = None
        self.timeout = 5

    def create_socket(self):
        """Create UDP socket for client"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.settimeout(self.timeout)
            print(f"Connected to DNS server at {self.server_host}:{self.server_port}")
            return True
        except Exception as e:
            print(f"Error creating socket: {e}")
            return False

    def encode_hostname(self, hostname):
        """Encode hostname to DNS format"""
        encoded = bytearray()
        parts = hostname.split('.')
        
        for part in parts:
            if len(part) > 63:
                raise ValueError("Label too long")
            encoded.append(len(part))
            encoded.extend(part.encode('utf-8'))
        
        encoded.append(0)  # Null terminator
        return bytes(encoded)

    def create_dns_query(self, hostname, query_type=1):
        """Create DNS query message"""
        transaction_id = random.randint(0, 65535)
        
        # DNS Header
        flags = 0x0100  # Standard query with recursion desired
        header = struct.pack('!HHHHHH', transaction_id, flags, 1, 0, 0, 0)
        
        # Question Section
        question = self.encode_hostname(hostname)
        question += struct.pack('!HH', query_type, 1)  # Type, Class
        
        return header + question, transaction_id

    def send_query(self, query_data):
        """Send DNS query to server"""
        try:
            self.socket.sendto(query_data, (self.server_host, self.server_port))
            print(f"Query sent to {self.server_host}:{self.server_port}")
            
            response_data, server_address = self.socket.recvfrom(512)
            print(f"Response received from {server_address}")
            
            return response_data
            
        except socket.timeout:
            print("Timeout waiting for server response")
            return None
        except Exception as e:
            print(f"Error sending query: {e}")
            return None

    def parse_simple_response(self, response_data, expected_transaction_id):
        """Simple response parser for testing"""
        if len(response_data) < 12:
            return False, "Response too short"
        
        try:
            header = struct.unpack('!HHHHHH', response_data[:12])
            transaction_id = header[0]
            flags = header[1]
            answer_count = header[3]
            
            if transaction_id != expected_transaction_id:
                return False, "Transaction ID mismatch"
            
            if not (flags & 0x8000):
                return False, "Not a response"
            
            rcode = flags & 0x000F
            if rcode == 0:
                return True, f"Success - {answer_count} answers"
            else:
                error_msgs = {1: "Format error", 2: "Server failure", 
                             3: "Name not found", 4: "Not implemented"}
                return False, error_msgs.get(rcode, f"Error code {rcode}")
            
        except Exception as e:
            return False, f"Parse error: {e}"

    def test_query(self, hostname, query_type_name='A'):
        """Test a DNS query"""
        query_types = {'A': 1, 'CNAME': 5}
        query_type = query_types.get(query_type_name.upper(), 1)
        
        try:
            query_data, transaction_id = self.create_dns_query(hostname, query_type)
            response_data = self.send_query(query_data)
            
            if response_data is None:
                return False, "No response received"
            
            success, message = self.parse_simple_response(response_data, transaction_id)
            return success, message
            
        except Exception as e:
            return False, f"Query failed: {e}"

    def close_connection(self):
        """Close client socket"""
        if self.socket:
            self.socket.close()

def test_dns_server():
    """Test DNS server with predefined queries"""
    print("DNS Server Automated Test")
    print("="*50)
    
    # Ask user for server details
    server_host = input("Enter DNS server address (default: localhost): ").strip()
    if not server_host:
        server_host = 'localhost'
    
    try:
        server_port = input("Enter DNS server port (default: 53): ").strip()
        if not server_port:
            server_port = 53
        else:
            server_port = int(server_port)
    except ValueError:
        print("Invalid port, using default 53")
        server_port = 53
    
    # Create client
    client = DNSTestClient(server_host, server_port)
    
    if not client.create_socket():
        print("Failed to connect to DNS server")
        return
    
    # Test cases
    test_cases = [
        ('example.com', 'A'),
        ('www.example.com', 'A'),
        ('www.example.com', 'CNAME'),
        ('test.com', 'A'),
        ('www.test.com', 'CNAME'),
        ('nonexistent.com', 'A'),
        ('google.com', 'A'),
        ('mail.example.com', 'CNAME')
    ]
    
    print(f"\nRunning automated tests against {server_host}:{server_port}...")
    print("-"*50)
    
    passed = 0
    total = len(test_cases)
    
    for i, (hostname, query_type) in enumerate(test_cases, 1):
        print(f"\nTest {i}: Querying {hostname} ({query_type} record)")
        success, message = client.test_query(hostname, query_type)
        
        if success:
            print(f"✓ Test passed: {message}")
            passed += 1
        else:
            print(f"✗ Test result: {message}")
        
        time.sleep(0.5)  # Brief pause between tests
    
    client.close_connection()
    print(f"\nTest Summary: {passed}/{total} tests passed")
    print("All tests completed!")

if __name__ == "__main__":
    test_dns_server()