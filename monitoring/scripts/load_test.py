#!/usr/bin/env python3
"""
Load Testing Script for PourYourMind Application
=================================================

This script generates simulated traffic to test the monitoring setup.
Run this while observing Grafana dashboards to see metrics in action.

Usage:
    python load_test.py [--duration SECONDS] [--threads NUM] [--endpoint URL]

Examples:
    python load_test.py --duration 300 --threads 10
    python load_test.py --endpoint http://localhost:8000/api/notes/ --threads 20
"""

import argparse
import requests
import threading
import time
import random
import sys
from datetime import datetime
from collections import defaultdict

# Statistics tracking
stats = {
    'requests': 0,
    'success': 0,
    'errors': 0,
    'total_latency': 0,
    'status_codes': defaultdict(int),
    'latencies': []
}
stats_lock = threading.Lock()

def make_request(endpoint, method='GET', data=None):
    """Make a single HTTP request and track statistics."""
    global stats
    
    start_time = time.time()
    try:
        if method == 'GET':
            response = requests.get(endpoint, timeout=10)
        elif method == 'POST':
            response = requests.post(endpoint, json=data, timeout=10)
        else:
            response = requests.get(endpoint, timeout=10)
        
        latency = time.time() - start_time
        
        with stats_lock:
            stats['requests'] += 1
            stats['total_latency'] += latency
            stats['latencies'].append(latency)
            stats['status_codes'][response.status_code] += 1
            
            if response.status_code < 400:
                stats['success'] += 1
            else:
                stats['errors'] += 1
                
    except requests.exceptions.RequestException as e:
        with stats_lock:
            stats['requests'] += 1
            stats['errors'] += 1
            stats['status_codes']['error'] += 1

def worker_thread(endpoint, duration, delay_range):
    """Worker thread that continuously makes requests."""
    end_time = time.time() + duration
    
    while time.time() < end_time:
        make_request(endpoint)
        # Random delay between requests (0.05 - 0.2 seconds)
        time.sleep(random.uniform(delay_range[0], delay_range[1]))

def mixed_workload_thread(base_url, duration):
    """Worker thread that simulates realistic mixed workload."""
    end_time = time.time() + duration
    
    endpoints = [
        (f'{base_url}/api/notes/', 'GET', None, 60),  # 60% - list notes
        (f'{base_url}/api/notes/1/', 'GET', None, 20),  # 20% - get single note
        (f'{base_url}/admin/', 'GET', None, 10),  # 10% - admin page
        (f'{base_url}/metrics', 'GET', None, 10),  # 10% - metrics
    ]
    
    while time.time() < end_time:
        # Weighted random selection
        r = random.randint(1, 100)
        cumulative = 0
        
        for endpoint, method, data, weight in endpoints:
            cumulative += weight
            if r <= cumulative:
                make_request(endpoint, method, data)
                break
        
        time.sleep(random.uniform(0.05, 0.3))

def print_stats(elapsed):
    """Print current statistics."""
    with stats_lock:
        rps = stats['requests'] / elapsed if elapsed > 0 else 0
        avg_latency = (stats['total_latency'] / stats['requests'] * 1000) if stats['requests'] > 0 else 0
        error_rate = (stats['errors'] / stats['requests'] * 100) if stats['requests'] > 0 else 0
        
        # Calculate percentiles
        if stats['latencies']:
            sorted_latencies = sorted(stats['latencies'])
            p50 = sorted_latencies[int(len(sorted_latencies) * 0.50)] * 1000
            p95 = sorted_latencies[int(len(sorted_latencies) * 0.95)] * 1000
            p99 = sorted_latencies[int(len(sorted_latencies) * 0.99)] * 1000
        else:
            p50 = p95 = p99 = 0
        
        print(f"\n{'='*60}")
        print(f"Load Test Statistics - {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*60}")
        print(f"Total Requests:    {stats['requests']:,}")
        print(f"Successful:        {stats['success']:,}")
        print(f"Errors:            {stats['errors']:,}")
        print(f"Error Rate:        {error_rate:.2f}%")
        print(f"Requests/sec:      {rps:.2f}")
        print(f"Avg Latency:       {avg_latency:.2f} ms")
        print(f"P50 Latency:       {p50:.2f} ms")
        print(f"P95 Latency:       {p95:.2f} ms")
        print(f"P99 Latency:       {p99:.2f} ms")
        print(f"\nStatus Codes:")
        for code, count in sorted(stats['status_codes'].items()):
            print(f"  {code}: {count:,}")
        print(f"{'='*60}")

def run_load_test(endpoint, duration, num_threads, mixed=False):
    """Run the load test with specified parameters."""
    print(f"\n🚀 Starting Load Test")
    print(f"   Endpoint: {endpoint}")
    print(f"   Duration: {duration} seconds")
    print(f"   Threads:  {num_threads}")
    print(f"   Mode:     {'Mixed Workload' if mixed else 'Single Endpoint'}")
    print(f"\nPress Ctrl+C to stop early...\n")
    
    threads = []
    start_time = time.time()
    
    # Start worker threads
    for i in range(num_threads):
        if mixed:
            base_url = endpoint.rsplit('/api', 1)[0] if '/api' in endpoint else endpoint.rstrip('/')
            t = threading.Thread(target=mixed_workload_thread, args=(base_url, duration))
        else:
            t = threading.Thread(target=worker_thread, args=(endpoint, duration, (0.05, 0.2)))
        t.daemon = True
        t.start()
        threads.append(t)
    
    # Print stats every 10 seconds
    try:
        stats_interval = 10
        next_stats = start_time + stats_interval
        
        while time.time() < start_time + duration:
            current_time = time.time()
            
            if current_time >= next_stats:
                elapsed = current_time - start_time
                print_stats(elapsed)
                next_stats += stats_interval
            
            time.sleep(1)
            
            # Simple progress indicator
            remaining = int(start_time + duration - current_time)
            sys.stdout.write(f"\r⏱  Time remaining: {remaining} seconds    ")
            sys.stdout.flush()
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Load test interrupted by user")
    
    # Final stats
    elapsed = time.time() - start_time
    print_stats(elapsed)
    
    print(f"\n✅ Load test completed!")
    print(f"   Total time: {elapsed:.2f} seconds")

def main():
    parser = argparse.ArgumentParser(
        description='Load Testing Script for PourYourMind Application',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --duration 60 --threads 5
  %(prog)s --endpoint http://localhost:8000/api/notes/ --threads 10
  %(prog)s --mixed --duration 300 --threads 20

Monitor the results in Grafana at http://localhost:3001
        """
    )
    
    parser.add_argument(
        '--endpoint', '-e',
        default='http://localhost:8000/api/notes/',
        help='Target endpoint URL (default: http://localhost:8000/api/notes/)'
    )
    
    parser.add_argument(
        '--duration', '-d',
        type=int,
        default=60,
        help='Test duration in seconds (default: 60)'
    )
    
    parser.add_argument(
        '--threads', '-t',
        type=int,
        default=5,
        help='Number of concurrent threads (default: 5)'
    )
    
    parser.add_argument(
        '--mixed', '-m',
        action='store_true',
        help='Use mixed workload (multiple endpoints with realistic distribution)'
    )
    
    args = parser.parse_args()
    
    # Validate endpoint
    if not args.endpoint.startswith('http'):
        args.endpoint = 'http://' + args.endpoint
    
    # Run the load test
    run_load_test(args.endpoint, args.duration, args.threads, args.mixed)

if __name__ == '__main__':
    main()









