# DNS Server Implementation - SIT202 Task 6.2C

A DNS server implementation in Python supporting A and CNAME records using UDP protocol.

**Student:** Michael Pappas  
**Unit:** SIT202 - Computer Networks and Communication  
**Task:** My DNS Server (Credit Task)

## 🎯 Project Overview

This project implements a DNS server from scratch without using existing DNS libraries. The server supports:
- A records (hostname to IP address translation)
- CNAME records (host aliasing)
- CNAME chain resolution
- Proper error handling
- UDP transport protocol on port 53

## 📁 Project Structure

```
dns-server-sit202/
├── dns_server.py              # Main DNS server implementation
├── dns_client.py              # Interactive client for testing
├── dns_test_script.py         # Automated testing script
├── README.md                  # This file
├── .gitignore                 # Git ignore rules
└── screenshots/               # Evidence screenshots (if included)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.6 or higher
- Administrator/sudo privileges (for port 53)

### Running the DNS Server

```bash
# Start the DNS server (requires sudo for port 53)
sudo python dns_server.py

# Alternative: Run without sudo (uses port 5353)
python dns_server.py
```

### Running the Client

```bash
# Interactive client
python dns_client.py

# Automated testing
python dns_test_script.py
```

## 🧪 Testing

### Pre-loaded Test Records

The server comes with these DNS records for testing:

| Hostname | Record Type | Value |
|----------|-------------|--------|
| example.com | A | 192.168.1.100 |
| test.com | A | 192.168.1.200 |
| google.com | A | 8.8.8.8 |
| www.example.com | CNAME | example.com |
| mail.example.com | CNAME | example.com |
| www.test.com | CNAME | test.com |

### Test Commands

```bash
# Test A records
example.com
test.com
google.com

# Test CNAME records  
www.example.com
mail.example.com
www.test.com

# Test error handling
nonexistent.com
```

## 🔧 Features Implemented

### DNS Server Features
- ✅ UDP transport protocol (port 53/5353)
- ✅ Standard DNS message format compliance
- ✅ A and CNAME record support
- ✅ CNAME chain resolution with loop detection
- ✅ Proper error codes (Format Error, Name Error, Server Failure, Not Implemented)
- ✅ Transaction ID validation
- ✅ Concurrent client handling with threading
- ✅ Debug logging and monitoring

### DNS Client Features
- ✅ Interactive menu interface
- ✅ Hostname input and query generation
- ✅ Response parsing and display
- ✅ Support for both A and CNAME queries
- ✅ Error handling and timeout management
- ✅ Continuation prompts for multiple queries
- ✅ Verbose mode with step-by-step process display

## 📋 Requirements Met

### Server Requirements
- [x] Uses UDP as transport protocol
- [x] Implements query and response messages
- [x] Supports A and CNAME resource records
- [x] Handles hostname-to-IP translation
- [x] Handles host aliasing
- [x] Displays startup message when running

### Client Requirements
- [x] Provides hostname/alias input in terminal
- [x] Sends DNS queries to server
- [x] Displays server responses in terminal
- [x] Prompts user to continue with more queries
- [x] Implements UDP socket client setup
- [x] Handles query generation
- [x] Manages response processing

## 🏗️ Architecture

### Server Architecture
```
Client Query → Parse → Lookup → Process → Generate Response → Send Response
     ↓           ↓        ↓         ↓            ↓               ↓
   Validate   Extract  Search   Format      Transmit      Log Results
   Format     Details Records  Message      via UDP
```

### Key Components
1. **Server Initialization** - Socket setup, record loading
2. **Main Server Loop** - Continuous query listening
3. **DNS Query Parsing** - Message format interpretation
4. **Query Processing** - Record lookup and response generation
5. **Error Handling** - Graceful failure management
6. **Response Transmission** - UDP response delivery

## 🔍 Technical Implementation

### DNS Message Format
- 12-byte header with transaction ID, flags, and counters
- Question section with encoded hostname and query type
- Answer section with resource records
- Network byte order (big-endian) compliance

### Error Handling
- **RCODE 0:** No error (successful query)
- **RCODE 1:** Format error (malformed query)
- **RCODE 2:** Server failure (internal error)
- **RCODE 3:** Name error (domain not found)
- **RCODE 4:** Not implemented (unsupported query type)

### Security Features
- Transaction ID matching for response validation
- Input validation on hostnames and IP addresses
- Bounds checking on message parsing
- Timeout handling for network operations

## 🎓 Learning Outcomes

This implementation demonstrates understanding of:
- DNS protocol mechanics and message formats
- UDP network programming in Python
- Client-server application architecture
- Binary data encoding/decoding
- Network protocol error handling
- Concurrent programming with threading
- Following technical specifications (RFC compliance)

## 📝 Usage Examples

### Example 1: A Record Query
```
Select option (1-3): 1
Enter hostname/domain name: example.com

DNS QUERY RESPONSE
==================================================
Query: example.com (A record)
Response Code: No error
Answers (1):
  1. example.com -> 192.168.1.100 (Type: A, TTL: 300)
```

### Example 2: CNAME Query
```
Select option (1-3): 2
Enter hostname/domain name: www.example.com

DNS QUERY RESPONSE
==================================================
Query: www.example.com (CNAME record)
Response Code: No error
Answers (1):
  1. www.example.com -> example.com (Type: CNAME, TTL: 300)
```

## 🐛 Troubleshooting

### Common Issues

**Permission Denied on Port 53:**
```bash
# Solution: Run with sudo or use alternative port
sudo python dns_server.py
# or
python dns_server.py  # Will use port 5353
```

**Client Connection Timeout:**
```bash
# Ensure server is running and check port number
# Match client port with server port (53 or 5353)
```

**Import Errors:**
```bash
# Ensure all files are in the same directory
# Check Python version (requires 3.6+)
python3 --version
```

## 📚 References

- RFC 1035: Domain Names - Implementation and Specification
- SIT202 Course Materials - Module 2: Transport Layer
- Python Socket Programming Documentation

## 🤝 Contributing

This is an academic project for SIT202. If you're a fellow student, feel free to learn from the implementation but make sure to complete your own work independently.

## 📄 License

This project is created for educational purposes as part of SIT202 coursework. See [LICENSE.md](LICENSE.md) for details on academic use restrictions.

**⚠️ Important:** This code is provided for educational reference only. Students must complete their own original work for academic submissions. Using this code in university assignments constitutes academic dishonesty.

---

**Note:** This implementation is for educational purposes and is not intended for production use. A production DNS server would require additional features like caching, security measures, and performance optimizations.