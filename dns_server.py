#!/usr/bin/env python3
"""
DNS Server Implementation - Task 6.2C
SIT202 - Computer Networks and Communication
Student: Michael Pappas

A DNS server implementation supporting A and CNAME records using UDP protocol.
"""

import socket
import struct
import threading
from datetime import datetime


class DNSServer:
    def __init__(self, host="localhost", port=53):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False

        # DNS Records Storage - hostname -> record type -> value
        self.dns_records = {
            "example.com": {"A": "192.168.1.100"},
            "test.com": {"A": "192.168.1.200"},
            "www.example.com": {"CNAME": "example.com"},
            "mail.example.com": {"CNAME": "example.com"},
            "google.com": {"A": "8.8.8.8"},
            "www.test.com": {"CNAME": "test.com"},
        }

        # DNS constants
        self.MAX_MESSAGE_SIZE = 512
        self.MAX_CNAME_CHAIN = 10

        # DNS Response Codes
        self.RCODE_NO_ERROR = 0
        self.RCODE_FORMAT_ERROR = 1
        self.RCODE_SERVER_FAILURE = 2
        self.RCODE_NAME_ERROR = 3
        self.RCODE_NOT_IMPLEMENTED = 4

    def initialize_server(self):
        """Initialize DNS server - Step 1 from pseudocode"""
        try:
            print("Initializing DNS Server...")

            # Create UDP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            # Bind to server address and port
            self.socket.bind((self.host, self.port))

            print(f"DNS Server initialized on {self.host}:{self.port}")
            print(f"Loaded {len(self.dns_records)} DNS records")
            print("DNS Server ready")

            return True

        except Exception as e:
            print(f"Error initializing server: {e}")
            return False

    def start_server(self):
        """Main server loop - Step 2 from pseudocode"""
        if not self.initialize_server():
            return

        self.running = True
        print(f"[{datetime.now()}] DNS Server started and listening...")

        try:
            while self.running:
                try:
                    # Listen for incoming DNS query
                    data, client_address = self.socket.recvfrom(self.MAX_MESSAGE_SIZE)

                    print(f"[{datetime.now()}] Received query from {client_address}")

                    # Process query in separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client_query, args=(data, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()

                except socket.error as e:
                    print(f"Socket error: {e}")
                    continue

        except KeyboardInterrupt:
            print("\nShutting down DNS server...")
        finally:
            self.stop_server()

    def handle_client_query(self, data, client_address):
        """Handle individual client query"""
        try:
            print(f"[DEBUG] Received {len(data)} bytes from {client_address}")

            # Validate query data
            if len(data) < 12:  # Minimum DNS header size
                print("Invalid query: too short")
                self.send_error_response(data, client_address, self.RCODE_FORMAT_ERROR)
                return

            # Parse DNS query
            parsed_query = self.parse_dns_query(data)
            if not parsed_query:
                print("Failed to parse DNS query")
                self.send_error_response(data, client_address, self.RCODE_FORMAT_ERROR)
                return

            print(
                f"[DEBUG] Parsed query: {parsed_query['hostname']}, type: {parsed_query['query_type']}"
            )

            # Process the query
            response = self.process_dns_query(parsed_query, data)

            # Send response back to client
            self.send_response(response, client_address)

        except Exception as e:
            print(f"Error handling client query: {e}")
            import traceback

            traceback.print_exc()
            self.send_error_response(data, client_address, self.RCODE_SERVER_FAILURE)

    def parse_dns_query(self, data):
        """Parse DNS query - Step 3 from pseudocode"""
        try:
            # Extract DNS header
            header = struct.unpack("!HHHHHH", data[:12])
            transaction_id = header[0]
            flags = header[1]
            question_count = header[2]

            # Validate this is a query
            if flags & 0x8000:  # QR bit set means response
                return None

            # Validate question count
            if question_count != 1:
                return None

            # Parse question section
            question_start = 12
            hostname, query_type, query_class = self.parse_question_section(
                data[question_start:]
            )

            if not hostname:
                return None

            # Convert hostname to lowercase 
            hostname = hostname.lower()

            return {
                "transaction_id": transaction_id,
                "flags": flags,
                "hostname": hostname,
                "query_type": query_type,
                "query_class": query_class,
                "original_data": data,
            }

        except Exception as e:
            print(f"Error parsing DNS query: {e}")
            return None

    def parse_question_section(self, data):
        """Parse the question section of DNS message"""
        try:
            # Parse hostname from DNS name format
            hostname_parts = []
            offset = 0

            while offset < len(data):
                length = data[offset]
                if length == 0:  # End of hostname
                    offset += 1
                    break

                # Extract label
                label = data[offset + 1 : offset + 1 + length].decode("utf-8")
                hostname_parts.append(label)
                offset += length + 1

            hostname = ".".join(hostname_parts)

            # Extract query type and class
            if offset + 4 > len(data):
                return None, None, None, None

            query_type = struct.unpack("!H", data[offset : offset + 2])[0]
            query_class = struct.unpack("!H", data[offset + 2 : offset + 4])[0]

            return hostname, query_type, query_class, offset + 4

        except Exception as e:
            print(f"Error parsing question section: {e}")
            return None, None, None, None

    def process_dns_query(self, query, original_data):
        """Process DNS query - Step 4 from pseudocode"""
        hostname = query["hostname"]
        query_type = query["query_type"]

        print(f"Processing query: {hostname}, type: {query_type}")

        # Query type decision logic
        if query_type == 1:  # A record
            return self.handle_a_record_query(query, original_data)
        elif query_type == 5:  # CNAME record
            return self.handle_cname_record_query(query, original_data)
        else:
            # Not implemented
            return self.generate_error_response(
                query, original_data, self.RCODE_NOT_IMPLEMENTED
            )

    def handle_a_record_query(self, query, original_data):
        """Handle A record query - Step 5 from pseudocode"""
        hostname = query["hostname"]

        # Search DNS records table
        if hostname in self.dns_records:
            records = self.dns_records[hostname]

            if "A" in records:
                # Direct A record found
                ip_address = records["A"]
                if self.validate_ipv4(ip_address):
                    print(f"Found A record: {hostname} -> {ip_address}")
                    return self.generate_a_response(
                        query, original_data, hostname, ip_address
                    )
                else:
                    print(f"Invalid IP address format: {ip_address}")
                    return self.generate_error_response(
                        query, original_data, self.RCODE_SERVER_FAILURE
                    )

            elif "CNAME" in records:
                # Only CNAME exists, follow chain
                print(f"Following CNAME chain for {hostname}")
                return self.resolve_cname_chain(query, original_data, hostname, "A")

            else:
                print(f"No A record found for {hostname}")
                return self.generate_error_response(
                    query, original_data, self.RCODE_NAME_ERROR
                )

        else:
            print(f"Hostname not found: {hostname}")
            return self.generate_error_response(
                query, original_data, self.RCODE_NAME_ERROR
            )

    def handle_cname_record_query(self, query, original_data):
        """Handle CNAME record query - Step 6 from pseudocode"""
        hostname = query["hostname"]

        # Search DNS records table
        if hostname in self.dns_records:
            records = self.dns_records[hostname]

            if "CNAME" in records:
                canonical_name = records["CNAME"]
                if self.validate_hostname(canonical_name):
                    print(f"Found CNAME record: {hostname} -> {canonical_name}")
                    return self.generate_cname_response(
                        query, original_data, hostname, canonical_name
                    )
                else:
                    print(f"Invalid canonical name format: {canonical_name}")
                    return self.generate_error_response(
                        query, original_data, self.RCODE_SERVER_FAILURE
                    )
            else:
                print(f"No CNAME record found for {hostname}")
                return self.generate_error_response(
                    query, original_data, self.RCODE_NAME_ERROR
                )
        else:
            print(f"Hostname not found: {hostname}")
            return self.generate_error_response(
                query, original_data, self.RCODE_NAME_ERROR
            )

    def resolve_cname_chain(self, query, original_data, hostname, target_type):
        """Resolve CNAME chain - Step 7 from pseudocode"""
        current_hostname = hostname
        chain_depth = 0
        chain_records = []

        while chain_depth < self.MAX_CNAME_CHAIN:
            if current_hostname not in self.dns_records:
                print(f"Chain broken: {current_hostname} not found")
                return self.generate_error_response(
                    query, original_data, self.RCODE_NAME_ERROR
                )

            records = self.dns_records[current_hostname]

            if "CNAME" in records:
                canonical_name = records["CNAME"]
                chain_records.append(("CNAME", current_hostname, canonical_name))
                current_hostname = canonical_name
                chain_depth += 1
                print(f"CNAME chain: {current_hostname}")

            elif target_type == "A" and "A" in records:
                # Found target A record
                ip_address = records["A"]
                chain_records.append(("A", current_hostname, ip_address))
                print(
                    f"CNAME chain resolved: final A record {current_hostname} -> {ip_address}"
                )
                return self.generate_a_response(
                    query, original_data, hostname, ip_address
                )

            else:
                print(
                    f"Chain incomplete: no {target_type} record for {current_hostname}"
                )
                return self.generate_error_response(
                    query, original_data, self.RCODE_NAME_ERROR
                )

        # Maximum chain depth exceeded
        print("CNAME chain depth exceeded")
        return self.generate_error_response(
            query, original_data, self.RCODE_SERVER_FAILURE
        )

    def generate_a_response(self, query, original_data, hostname, ip_address):
        """Generate A record response"""
        response = bytearray()

        # Copy original header and modify
        header = struct.unpack("!HHHHHH", original_data[:12])
        transaction_id = header[0]

        # Create response header
        flags = 0x8400  # Response, no error
        question_count = 1
        answer_count = 1
        authority_count = 0
        additional_count = 0

        response_header = struct.pack(
            "!HHHHHH",
            transaction_id,
            flags,
            question_count,
            answer_count,
            authority_count,
            additional_count,
        )
        response.extend(response_header)

        # Copy question section
        question_end = self.find_question_end(original_data[12:]) + 12
        response.extend(original_data[12:question_end])

        # Add answer section
        # Name (pointer to question)
        response.extend(b"\xc0\x0c")  # Pointer to offset 12

        # Type (A = 1), Class (IN = 1)
        response.extend(struct.pack("!HH", 1, 1))

        # TTL (300 seconds)
        response.extend(struct.pack("!I", 300))

        # Data length (4 for IPv4)
        response.extend(struct.pack("!H", 4))

        # IP address
        ip_parts = ip_address.split(".")
        ip_bytes = bytes([int(part) for part in ip_parts])
        response.extend(ip_bytes)

        return bytes(response)

    def generate_cname_response(self, query, original_data, canonical_name):
        """Generate CNAME record response"""
        response = bytearray()

        # Copy original header and modify
        header = struct.unpack("!HHHHHH", original_data[:12])
        transaction_id = header[0]

        # Create response header
        flags = 0x8400  # Response, no error
        question_count = 1
        answer_count = 1
        authority_count = 0
        additional_count = 0

        response_header = struct.pack(
            "!HHHHHH",
            transaction_id,
            flags,
            question_count,
            answer_count,
            authority_count,
            additional_count,
        )
        response.extend(response_header)

        # Copy question section
        question_end = self.find_question_end(original_data[12:]) + 12
        response.extend(original_data[12:question_end])

        # Add answer section
        # Name (pointer to question)
        response.extend(b"\xc0\x0c")  # Pointer to offset 12 (question name)

        # Type (CNAME = 5), Class (IN = 1)
        response.extend(struct.pack("!HH", 5, 1))

        # TTL (300 seconds)
        response.extend(struct.pack("!I", 300))

        # Encode canonical name
        cname_encoded = self.encode_hostname(canonical_name)

        # Data length
        response.extend(struct.pack("!H", len(cname_encoded)))

        # Canonical name
        response.extend(cname_encoded)

        return bytes(response)

    def generate_error_response(self, query, original_data, error_code):
        """Generate error response"""
        response = bytearray()

        # Copy original header and modify
        header = struct.unpack("!HHHHHH", original_data[:12])
        transaction_id = header[0]

        # Create error response header
        flags = 0x8400 | error_code  # Response with error code
        question_count = 1
        answer_count = 0
        authority_count = 0
        additional_count = 0

        response_header = struct.pack(
            "!HHHHHH",
            transaction_id,
            flags,
            question_count,
            answer_count,
            authority_count,
            additional_count,
        )
        response.extend(response_header)

        # Copy question section
        question_end = self.find_question_end(original_data[12:]) + 12
        response.extend(original_data[12:question_end])

        return bytes(response)

    def send_error_response(self, original_data, client_address, error_code):
        """Send error response for invalid queries"""
        try:
            # Create minimal error response
            if len(original_data) >= 12:
                header = struct.unpack("!HHHHHH", original_data[:12])
                transaction_id = header[0]
            else:
                transaction_id = 0

            # Create error response header
            flags = 0x8400 | error_code
            response_header = struct.pack("!HHHHHH", transaction_id, flags, 0, 0, 0, 0)

            self.socket.sendto(response_header, client_address)

        except Exception as e:
            print(f"Error sending error response: {e}")

    def send_response(self, response, client_address):
        """Send DNS response - Step 9 from pseudocode"""
        try:
            self.socket.sendto(response, client_address)
            print(f"Response sent to {client_address}")

        except Exception as e:
            print(f"Error sending response: {e}")

    def find_question_end(self, data):
        """Find the end of question section"""
        offset = 0
        while offset < len(data):
            length = data[offset]
            if length == 0:
                return offset + 5  # +1 for null terminator, +4 for type and class
            offset += length + 1
        return len(data)

    def encode_hostname(self, hostname):
        """Encode hostname to DNS format"""
        encoded = bytearray()
        parts = hostname.split(".")

        for part in parts:
            encoded.append(len(part))
            encoded.extend(part.encode("utf-8"))

        encoded.append(0)  # Null terminator
        return bytes(encoded)

    def validate_ipv4(self, ip_address):
        """Validate IPv4 address format"""
        try:
            parts = ip_address.split(".")
            if len(parts) != 4:
                return False

            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False

            return True

        except ValueError:
            return False

    def validate_hostname(self, hostname):
        """Validate hostname format"""
        if not hostname or len(hostname) > 253:
            return False

        parts = hostname.split(".")
        for part in parts:
            if not part or len(part) > 63:
                return False

            # Check for valid characters (simplified)
            if not part.replace("-", "").replace("_", "").isalnum():
                return False

        return True

    def stop_server(self):
        """Stop the DNS server"""
        self.running = False
        if self.socket:
            self.socket.close()
        print("DNS Server stopped")


def main():
    # Create and start DNS server
    try:
        # Try to bind to port 53 
        dns_server = DNSServer("localhost", 53)
    except PermissionError:
        # Fall back to port 5353 
        print("Port 53 requires admin privileges, using port 5353")
        dns_server = DNSServer("localhost", 5353)

    try:
        dns_server.start_server()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        dns_server.stop_server()


if __name__ == "__main__":
    main()
