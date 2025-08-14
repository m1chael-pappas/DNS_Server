#!/usr/bin/env python3
"""
DNS Client - Task 6.2C
SIT202 - Computer Networks and Communication
Student: Michael Pappas

Enhanced DNS client that shows detailed step-by-step process for demonstration.
"""

import socket
import struct
import random
import time
from datetime import datetime


class DNSClient:
    def __init__(self, server_host="localhost", server_port=53):
        self.server_host = server_host
        self.server_port = server_port
        self.socket = None
        self.timeout = 5
        self.verbose = True

    def log(self, message):
        """Log message"""
        if self.verbose:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

    def create_socket(self):
        """Create UDP socket"""
        self.log("🔧 STEP 1: Creating UDP socket for DNS client...")
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.settimeout(self.timeout)
            self.log("✅ UDP socket created successfully")
            self.log(
                f"🌐 Connecting to DNS server at {self.server_host}:{self.server_port}"
            )
            self.log(f"⏱️  Socket timeout set to {self.timeout} seconds")
            return True
        except Exception as e:
            self.log(f"❌ Error creating socket: {e}")
            return False

    def create_dns_query(self, hostname, query_type=1):
        """Create DNS query"""
        self.log("🔧 STEP 2: Generating DNS query message...")

        # Generate transaction ID
        transaction_id = random.randint(0, 65535)
        self.log(f"🎲 Generated Transaction ID: {transaction_id}")

        # DNS Header creation
        self.log("📝 Creating DNS header...")
        flags = 0x0100
        questions = 1
        answer_rrs = 0
        authority_rrs = 0
        additional_rrs = 0

        header = struct.pack(
            "!HHHHHH",
            transaction_id,
            flags,
            questions,
            answer_rrs,
            authority_rrs,
            additional_rrs,
        )

        self.log("   📋 Header details:")
        self.log(f"      - Transaction ID: {transaction_id}")
        self.log(f"      - Flags: 0x{flags:04X} (Standard query)")
        self.log(f"      - Questions: {questions}")
        self.log(f"      - Answer RRs: {answer_rrs}")

        # Question Section creation
        self.log("📝 Creating question section...")
        question = self.encode_hostname(hostname)
        question += struct.pack("!HH", query_type, 1)  # Type, Class (Internet = 1)

        query_types = {1: "A", 5: "CNAME"}
        type_name = query_types.get(query_type, f"TYPE{query_type}")
        self.log("   📋 Question details:")
        self.log(f"      - Hostname: {hostname}")
        self.log(f"      - Query Type: {type_name} ({query_type})")
        self.log("      - Query Class: IN (1)")

        complete_query = header + question
        self.log(f"✅ DNS query created - Total size: {len(complete_query)} bytes")

        return complete_query, transaction_id

    def encode_hostname(self, hostname):
        """Encode hostname to DNS format"""
        self.log(f"🔤 Encoding hostname '{hostname}' to DNS format...")
        encoded = bytearray()
        parts = hostname.split(".")

        for i, part in enumerate(parts):
            if len(part) > 63:
                raise ValueError("Label too long")
            encoded.append(len(part))
            encoded.extend(part.encode("utf-8"))
            self.log(f"   - Label {i + 1}: '{part}' ({len(part)} bytes)")

        encoded.append(0)  # Null terminator
        self.log(f"✅ Hostname encoded - {len(encoded)} bytes")
        return bytes(encoded)

    def send_query(self, query_data):
        """Send DNS query"""
        self.log("🔧 STEP 3: Sending DNS query to server...")
        try:
            # Send query
            start_time = time.time()
            self.log(
                f"📤 Sending {len(query_data)} bytes to {self.server_host}:{self.server_port}"
            )
            self.socket.sendto(query_data, (self.server_host, self.server_port))
            self.log("✅ Query sent successfully")

            # Wait for response
            self.log("⏳ Waiting for response from DNS server...")
            response_data, server_address = self.socket.recvfrom(512)
            response_time = (time.time() - start_time) * 1000

            self.log(f"📥 Response received from {server_address}")
            self.log(f"📊 Response size: {len(response_data)} bytes")
            self.log(f"⚡ Response time: {response_time:.2f} ms")

            return response_data

        except socket.timeout:
            self.log("❌ Timeout waiting for server response")
            return None
        except Exception as e:
            self.log(f"❌ Error sending query: {e}")
            return None

    def parse_dns_response(self, response_data, expected_transaction_id):
        """Parse DNS response"""
        self.log("🔧 STEP 4: Parsing DNS response...")

        if len(response_data) < 12:
            self.log("❌ Invalid response: too short")
            return None

        try:
            # Parse header
            self.log("📝 Parsing response header...")
            header = struct.unpack("!HHHHHH", response_data[:12])
            transaction_id = header[0]
            flags = header[1]
            question_count = header[2]
            answer_count = header[3]
            authority_count = header[4]
            additional_count = header[5]

            self.log("   📋 Header details:")
            self.log(f"      - Transaction ID: {transaction_id}")
            self.log(f"      - Flags: 0x{flags:04X}")
            self.log(f"      - Questions: {question_count}")
            self.log(f"      - Answers: {answer_count}")
            self.log(f"      - Authority: {authority_count}")
            self.log(f"      - Additional: {additional_count}")

            # Verify transaction ID
            if transaction_id != expected_transaction_id:
                self.log(
                    f"❌ Transaction ID mismatch: expected {expected_transaction_id}, got {transaction_id}"
                )
                return None
            else:
                self.log("✅ Transaction ID matches")

            # Check if this is a response
            if not (flags & 0x8000):
                self.log("❌ Not a response message")
                return None
            else:
                self.log("✅ Valid response message")

            # Extract response code
            rcode = flags & 0x000F
            rcode_messages = {
                0: "No error",
                1: "Format error",
                2: "Server failure",
                3: "Name error (domain not found)",
                4: "Not implemented",
                5: "Refused",
            }

            rcode_message = rcode_messages.get(rcode, f"Unknown error ({rcode})")
            self.log(f"📋 Response Code: {rcode} - {rcode_message}")

            response_info = {
                "transaction_id": transaction_id,
                "flags": flags,
                "rcode": rcode,
                "rcode_message": rcode_message,
                "question_count": question_count,
                "answer_count": answer_count,
                "answers": [],
            }

            # Parse questions (skip them)
            offset = 12
            self.log(f"📝 Skipping {question_count} question(s)...")
            for i in range(question_count):
                offset = self.skip_question(response_data, offset)
                if offset is None:
                    return None

            # Parse answers
            self.log(f"📝 Parsing {answer_count} answer(s)...")
            for i in range(answer_count):
                answer, offset = self.parse_answer(response_data, offset)
                if answer is None:
                    break
                response_info["answers"].append(answer)
                self.log(
                    f"   ✅ Answer {i + 1}: {answer['name']} -> {answer['data']} ({answer['type']})"
                )

            self.log("✅ Response parsed successfully")
            return response_info

        except Exception as e:
            self.log(f"❌ Error parsing response: {e}")
            return None

    def skip_question(self, data, offset):
        """Skip question section in DNS message"""
        try:
            # Skip name
            while offset < len(data):
                length = data[offset]
                if length == 0:
                    offset += 1
                    break
                elif length & 0xC0:  # Compression pointer
                    offset += 2
                    break
                else:
                    offset += length + 1

            # Skip type and class (4 bytes)
            offset += 4
            return offset

        except Exception:
            return None

    def parse_answer(self, data, offset):
        """Parse answer section in DNS message"""
        try:
            # Parse name (may be compressed)
            name, offset = self.parse_name(data, offset)

            if offset + 10 > len(data):
                return None, None

            # Parse type, class, TTL, data length
            record_type = struct.unpack("!H", data[offset : offset + 2])[0]
            record_class = struct.unpack("!H", data[offset + 2 : offset + 4])[0]
            ttl = struct.unpack("!I", data[offset + 4 : offset + 8])[0]
            data_length = struct.unpack("!H", data[offset + 8 : offset + 10])[0]

            offset += 10

            # Parse record data based on type
            if record_type == 1:  # A record
                if data_length != 4:
                    return None, offset + data_length

                ip_bytes = data[offset : offset + 4]
                ip_address = ".".join([str(b) for b in ip_bytes])

                answer = {
                    "name": name,
                    "type": "A",
                    "class": record_class,
                    "ttl": ttl,
                    "data": ip_address,
                }

            elif record_type == 5:  # CNAME record
                cname, _ = self.parse_name(data, offset)

                answer = {
                    "name": name,
                    "type": "CNAME",
                    "class": record_class,
                    "ttl": ttl,
                    "data": cname,
                }
            else:
                # Unknown record type
                answer = {
                    "name": name,
                    "type": f"TYPE{record_type}",
                    "class": record_class,
                    "ttl": ttl,
                    "data": f"{data_length} bytes",
                }

            offset += data_length
            return answer, offset

        except Exception as e:
            self.log(f"❌ Error parsing answer: {e}")
            return None, None

    def parse_name(self, data, offset):
        """Parse DNS name (handles compression)"""
        name_parts = []
        jumped = False
        jump_offset = offset

        while offset < len(data):
            length = data[offset]

            if length == 0:
                offset += 1
                break
            elif length & 0xC0:  # Compression pointer
                if not jumped:
                    jump_offset = offset + 2
                pointer = struct.unpack("!H", data[offset : offset + 2])[0] & 0x3FFF
                offset = pointer
                jumped = True
            else:
                offset += 1
                if offset + length > len(data):
                    break
                name_parts.append(data[offset : offset + length].decode("utf-8"))
                offset += length

        if jumped:
            offset = jump_offset

        return ".".join(name_parts), offset

    def display_response(self, response_info, hostname, query_type_name):
        """Display DNS response"""
        print("\n" + "=" * 60)
        print("🎯 DNS QUERY RESPONSE SUMMARY")
        print("=" * 60)

        # Display query information
        print("📝 Query Details:")
        print(f"   🌐 Hostname: {hostname}")
        print(f"   📋 Record Type: {query_type_name}")
        print(f"   🎲 Transaction ID: {response_info['transaction_id']}")
        print(f"   📊 Response Code: {response_info['rcode_message']}")

        # Display answers
        if response_info["answer_count"] == 0:
            print("\n❌ No answers found")
        else:
            print(f"\n✅ Answers Found ({response_info['answer_count']}):")
            for i, answer in enumerate(response_info["answers"], 1):
                print(f"   {i}. 🎯 {answer['name']} -> {answer['data']}")
                print(f"      📋 Type: {answer['type']}")
                print(f"      ⏱️  TTL: {answer['ttl']} seconds")

        print("=" * 60)

    def query_dns(self, hostname, query_type_name="A"):
        """Perform DNS query"""
        query_types = {"A": 1, "CNAME": 5}
        query_type = query_types.get(query_type_name.upper(), 1)

        print(f"\n🚀 Starting DNS query for {hostname} ({query_type_name} record)")
        print("=" * 60)

        try:
            # Step 1: Create query
            query_data, transaction_id = self.create_dns_query(hostname, query_type)

            # Step 2: Send query and get response
            response_data = self.send_query(query_data)

            if response_data is None:
                self.log("❌ Failed to get response from server")
                return False

            # Step 3: Parse response
            response_info = self.parse_dns_response(response_data, transaction_id)

            if response_info is None:
                self.log("❌ Failed to parse server response")
                return False

            # Step 4: Display results
            self.display_response(response_info, hostname, query_type_name)
            return True

        except Exception as e:
            self.log(f"❌ Error performing DNS query: {e}")
            return False

    def close_connection(self):
        """Close client socket"""
        if self.socket:
            self.socket.close()
            self.log("🔌 Connection closed")


def main():
    """Main client program"""
    print("🌟 DNS Client - Task 6.2C")
    print("SIT202 - Computer Networks and Communication")
    print("=" * 60)

    # Get server details
    server_host = input("Enter DNS server address (default: localhost): ").strip()
    if not server_host:
        server_host = "localhost"

    try:
        server_port = input("Enter DNS server port (default: 53): ").strip()
        if not server_port:
            server_port = 53
        else:
            server_port = int(server_port)
    except ValueError:
        print("Invalid port number, using default port 53")
        server_port = 53

    # Create DNS client
    client = DNSClient(server_host, server_port)

    # Create socket connection
    if not client.create_socket():
        print("Failed to create connection to DNS server")
        return

    try:
        while True:
            print("\n" + "=" * 60)
            print("🎯 DNS Query Options:")
            print("1. 🅰️  A Record Query (Hostname to IP)")
            print("2. 🔗 CNAME Record Query (Canonical Name)")
            print("3. 🚪 Exit")

            choice = input("\nSelect option (1-3): ").strip()

            if choice == "3":
                print("👋 Exiting DNS client...")
                break
            elif choice in ["1", "2"]:
                # Get hostname from user
                hostname = input("Enter hostname/domain name: ").strip()

                if not hostname:
                    print("❌ Invalid hostname - please enter a valid domain name")
                    continue

                # Determine query type
                if choice == "1":
                    query_type = "A"
                else:
                    query_type = "CNAME"

                # Perform DNS query 
                success = client.query_dns(hostname, query_type)

                if success:
                    print("\n✅ Query completed successfully!")
                else:
                    print("\n❌ Query failed!")

                continue_choice = (
                    input("\n🔄 Would you like to perform another DNS query? (y/n): ")
                    .strip()
                    .lower()
                )
                if continue_choice not in ["y", "yes"]:
                    print("👋 Exiting DNS client...")
                    break
            else:
                print("❌ Invalid option. Please select 1, 2, or 3.")

    except KeyboardInterrupt:
        print("\n\n👋 Exiting DNS client...")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        client.close_connection()


if __name__ == "__main__":
    main()
