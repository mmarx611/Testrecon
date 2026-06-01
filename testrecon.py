#!/usr/bin/env python3
"""
SIMPLE ALL-IN-ONE RECONNAISSANCE TOOL
Beginner-friendly - outputs readable text only
"""

import argparse
import socket
import subprocess
import sys
from datetime import datetime

class SimpleRecon:
    def __init__(self, target):
        self.target = target
        self.results = []
        
    def print_banner(self):
        print("\n" + "="*60)
        print(f" RECONNAISSANCE TOOL - Target: {self.target}")
        print("="*60)
    
    def save_to_file(self):
        """Save all results to a simple text file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recon_{self.target}_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write(f"RECONNAISSANCE REPORT\n")
            f.write(f"Target: {self.target}\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*60 + "\n\n")
            f.write("\n".join(self.results))
        
        print(f"\n✅ Results saved to: {filename}")
        return filename
    
    # ============ MODULES ============
    
    def dns_lookup(self):
        """DNS lookup - finds IP address"""
        print("\n📡 DNS LOOKUP")
        print("-"*40)
        
        try:
            ip = socket.gethostbyname(self.target)
            result = f"Domain: {self.target}\nIP Address: {ip}"
            print(result)
            self.results.append(result)
            
            # Try reverse DNS
            try:
                hostname = socket.gethostbyaddr(ip)[0]
                rev_result = f"Reverse DNS: {hostname}"
                print(rev_result)
                self.results.append(rev_result)
            except:
                pass
                
        except:
            error = f"❌ Could not resolve {self.target}"
            print(error)
            self.results.append(error)
    
    def ping_test(self):
        """Test if host is alive"""
        print("\n🏓 PING TEST")
        print("-"*40)
        
        try:
            # Try to ping once
            result = subprocess.run(['ping', '-c', '1', '-W', '2', self.target], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                # Extract ping time if available
                if "time=" in result.stdout:
                    time_ms = result.stdout.split("time=")[1].split(" ")[0]
                    output = f"✅ Host is reachable (Response: {time_ms}ms)"
                else:
                    output = "✅ Host is reachable"
            else:
                output = "⚠️  Host is not responding to ping (may be blocked)"
            
            print(output)
            self.results.append(output)
        except:
            error = "❌ Ping test failed"
            print(error)
            self.results.append(error)
    
    def port_scan(self, ports=None):
        """Scan for open ports"""
        print("\n🔌 PORT SCAN")
        print("-"*40)
        
        # Default common ports
        if ports is None:
            port_list = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3306, 3389, 5432, 8080, 8443]
        else:
            port_list = [int(p.strip()) for p in ports.split(",")]
        
        print(f"Scanning {len(port_list)} ports...")
        open_ports = []
        
        for port in port_list:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((self.target, port))
            
            if result == 0:
                # Common service names
                services = {
                    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
                    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS",
                    993: "IMAPS", 995: "POP3S", 3306: "MySQL", 3389: "RDP",
                    5432: "PostgreSQL", 8080: "HTTP-Alt", 8443: "HTTPS-Alt"
                }
                service = services.get(port, "Unknown")
                
                result_text = f"✅ Port {port} is OPEN ({service})"
                print(f"  {result_text}")
                open_ports.append(result_text)
            
            sock.close()
        
        if open_ports:
            self.results.append(f"Open ports found: {len(open_ports)}")
            self.results.extend(open_ports)
        else:
            no_ports = "❌ No open ports found"
            print(f"\n{no_ports}")
            self.results.append(no_ports)
    
    def subdomain_finder(self):
        """Find common subdomains"""
        print("\n🌐 SUBDOMAIN FINDER")
        print("-"*40)
        
        # List of common subdomains
        subdomains = [
            "www", "mail", "ftp", "blog", "shop", "api", "dev", "test",
            "admin", "cpanel", "webmail", "secure", "portal", "vpn",
            "ns1", "ns2", "smtp", "pop", "imap", "staging", "beta",
            "demo", "app", "login", "account", "support", "docs"
        ]
        
        print(f"Checking {len(subdomains)} common subdomains...")
        found = []
        
        for sub in subdomains:
            full = f"{sub}.{self.target}"
            try:
                ip = socket.gethostbyname(full)
                result = f"✅ {full} -> {ip}"
                print(f"  {result}")
                found.append(result)
            except:
                pass  # Silent fail for subdomains not found
        
        if found:
            self.results.append(f"Found {len(found)} subdomains:")
            self.results.extend(found)
        else:
            none_found = "❌ No subdomains found"
            print(f"\n{none_found}")
            self.results.append(none_found)
    
    def http_check(self):
        """Check HTTP/HTTPS services (using curl command)"""
        print("\n🌍 HTTP/HTTPS CHECK")
        print("-"*40)
        
        for protocol in ["http://", "https://"]:
            url = f"{protocol}{self.target}"
            print(f"Checking {url}...")
            
            # Use curl command (available on most systems)
            try:
                result = subprocess.run(['curl', '-I', '-s', '-o', '/dev/null', '-w', '%{http_code}', 
                                       '--max-time', '5', url], 
                                      capture_output=True, text=True)
                
                status_code = result.stdout.strip()
                
                if status_code == "000":
                    output = f"  ❌ {url} - No response"
                elif status_code == "200":
                    output = f"  ✅ {url} - Status: {status_code} (OK)"
                elif status_code in ["301", "302"]:
                    output = f"  🔄 {url} - Status: {status_code} (Redirect)"
                elif status_code == "403":
                    output = f"  🔒 {url} - Status: {status_code} (Forbidden)"
                elif status_code == "404":
                    output = f"  ❌ {url} - Status: {status_code} (Not Found)"
                else:
                    output = f"  ℹ️  {url} - Status: {status_code}"
                
                print(output)
                self.results.append(output)
                
            except:
                error = f"  ❌ {url} - Connection failed"
                print(error)
                self.results.append(error)
    
    def whois_check(self):
        """Simple WHOIS lookup"""
        print("\n📋 WHOIS LOOKUP")
        print("-"*40)
        
        try:
            result = subprocess.run(['whois', self.target], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                # Extract important information
                important = []
                keywords = ['Domain Name:', 'Registrar:', 'Creation Date:', 
                           'Expiry Date:', 'Name Server:', 'Status:']
                
                for line in lines[:30]:  # First 30 lines have key info
                    for keyword in keywords:
                        if keyword in line:
                            important.append(line.strip())
                            print(f"  {line.strip()}")
                            break
                
                if important:
                    self.results.extend(important)
                else:
                    output = "  ℹ️  Limited WHOIS information available"
                    print(output)
                    self.results.append(output)
            else:
                output = "  ❌ WHOIS lookup failed"
                print(output)
                self.results.append(output)
                
        except FileNotFoundError:
            output = "  ⚠️  WHOIS command not found (install whois package)"
            print(output)
            self.results.append(output)
        except:
            output = "  ❌ WHOIS lookup error"
            print(output)
            self.results.append(output)
    
    def full_recon(self):
        """Run everything"""
        self.print_banner()
        self.dns_lookup()
        self.ping_test()
        self.port_scan()
        self.subdomain_finder()
        self.http_check()
        self.whois_check()
        
        print("\n" + "="*60)
        print(" SCAN COMPLETE!")
        print("="*60)
        
        self.save_to_file()


def main():
    parser = argparse.ArgumentParser(
        description="SIMPLE RECONNAISSANCE TOOL - Beginner friendly",
        epilog="""
╔════════════════════════════════════════════════════════════╗
║  EXAMPLES:                                                 ║
║                                                            ║
║  python3 recon.py example.com --all                       ║
║  python3 recon.py example.com --dns --ping                ║
║  python3 recon.py example.com --ports 22,80,443          ║
║  python3 recon.py 192.168.1.1 --port-scan                ║
║  python3 recon.py example.com --subdomains --http        ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Target is required
    parser.add_argument("target", help="Target domain or IP address")
    
    # Module flags
    parser.add_argument("--all", action="store_true", help="Run ALL reconnaissance modules")
    parser.add_argument("--dns", action="store_true", help="DNS lookup only")
    parser.add_argument("--ping", action="store_true", help="Ping test only")
    parser.add_argument("--port-scan", action="store_true", help="Port scan only")
    parser.add_argument("--ports", help="Specific ports to scan (example: 22,80,443)")
    parser.add_argument("--subdomains", action="store_true", help="Find subdomains")
    parser.add_argument("--http", action="store_true", help="Check HTTP/HTTPS")
    parser.add_argument("--whois", action="store_true", help="WHOIS lookup")
    
    args = parser.parse_args()
    
    # If no module selected, show help
    if not any([args.all, args.dns, args.ping, args.port_scan, args.ports, 
                args.subdomains, args.http, args.whois]):
        parser.print_help()
        sys.exit(1)
    
    # Create recon object
    recon = SimpleRecon(args.target)
    
    # Run selected modules
    if args.all:
        recon.full_recon()
    else:
        print("\n" + "🔍"*30)
        print(f" TARGET: {args.target}")
        print("🔍"*30)
        
        if args.dns:
            recon.dns_lookup()
        if args.ping:
            recon.ping_test()
        if args.port_scan or args.ports:
            recon.port_scan(args.ports)
        if args.subdomains:
            recon.subdomain_finder()
        if args.http:
            recon.http_check()
        if args.whois:
            recon.whois_check()
        
        # Save results even for partial scans
        if any([args.dns, args.ping, args.port_scan, args.ports, 
                args.subdomains, args.http, args.whois]):
            recon.save_to_file()
    
    print("\n✅ Done!")

if __name__ == "__main__":
    main()
