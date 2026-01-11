#!/usr/bin/env python3
"""
Quick Rate Limiter Test - Better Concurrency
=============================================

This version starts all requests at exactly the same time using a barrier.
"""

import requests
import threading
import time
from collections import defaultdict

results = defaultdict(int)
results_lock = threading.Lock()
start_times = {}
end_times = {}


def make_request(request_id, start_barrier):
    """Make a POST request to test rate limiter"""
    # Wait for all threads to be ready
    start_barrier.wait()
    
    try:
        start_time = time.time()
        start_times[request_id] = start_time
        
        # Use dedicated test endpoint with built-in delay
        url = 'http://localhost:8000/api/test/rate-limiter/'
        response = requests.post(url, timeout=10)
        
        end_time = time.time()
        end_times[request_id] = end_time
        
        status_code = response.status_code
        elapsed = end_time - start_time
        
        with results_lock:
            results[status_code] += 1
        
        print(f'Request {request_id:2d}: Status {status_code} | Elapsed: {elapsed:.3f}s')
        
        if status_code == 429:
            try:
                error_data = response.json()
                print(f'  ⏱ Rate Limited: {error_data.get("message", "")}')
            except:
                pass
        
        return status_code, elapsed
    except Exception as e:
        with results_lock:
            results['error'] += 1
        print(f'Request {request_id}: Exception - {e}')
        return None, None


def run_test(num_requests=10):
    """Run concurrent requests to test rate limiter"""
    start_barrier = threading.Barrier(num_requests)
    
    print(f"\n{'='*70}")
    print(f"Rate Limiter Test - {num_requests} Concurrent Requests")
    print(f"Using: /api/test/rate-limiter/ (1 second delay per request)")
    print(f"{'='*70}")
    print("\nRate limiter allows max 2 concurrent operations per worker.")
    print("Version B has 2 workers → Total capacity = 4 concurrent operations")
    print("Expected: First 4 succeed (200), rest rate limited (429)")
    print("\n⚠️  NOTE: Rate limiting only visible with multiple workers/threads!")
    print("   Version A (1 worker): Sequential processing - no rate limiting visible")
    print("   Version B (2 workers, 4 threads): Concurrent - rate limiting works\n")
    
    threads = []
    test_start = time.time()
    
    # Create all threads
    for i in range(1, num_requests + 1):
        t = threading.Thread(target=make_request, args=(i, start_barrier))
        threads.append(t)
    
    print("Starting all requests at the same time using barrier...\n")
    # Start all threads - they'll wait at the barrier
    for t in threads:
        t.start()
    
    # Wait for all threads to complete
    for t in threads:
        t.join()
    
    test_elapsed = time.time() - test_start
    
    # Print summary
    print(f"\n{'='*70}")
    print("Test Results Summary")
    print(f"{'='*70}")
    print(f"Total Requests: {num_requests}")
    print(f"Total Test Time: {test_elapsed:.2f} seconds")
    print(f"\nStatus Code Distribution:")
    # Sort by converting status codes to strings for comparison
    for status, count in sorted(results.items(), key=lambda x: str(x[0])):
        if status == 'error':
            print(f"  Errors: {count}")
        else:
            print(f"  {status}: {count}")
    
    print(f"\n{'='*70}")
    print("Analysis:")
    print(f"{'='*70}")
    
    success_count = results.get(200, 0)
    rate_limited_count = results.get(429, 0)
    
    print(f"✓ Successful (200): {success_count}")
    print(f"⏱ Rate Limited (429): {rate_limited_count}")
    
    if rate_limited_count > 0:
        print(f"\n✅ Rate limiter is working! {rate_limited_count} requests were rate limited.")
        print(f"   The semaphore successfully limited concurrent operations (2 per worker = 4 total).")
    else:
        print(f"\n⚠️  No rate limiting observed.")
        
        # Check if requests were sequential (Version A behavior)
        elapsed_times = []
        if start_times and end_times:
            elapsed_times = [end_times[i] - start_times[i] for i in range(1, num_requests + 1) if i in end_times and i in start_times]
        
        if elapsed_times and len(elapsed_times) > 1:
            time_diffs = [elapsed_times[i] - elapsed_times[i-1] for i in range(1, len(elapsed_times))]
            if time_diffs and all(diff > 0.9 for diff in time_diffs[:5]):  # If differences are ~1s
                print(f"   ⚠️  Requests are being processed SEQUENTIALLY (not concurrent).")
                print(f"   This is expected with Version A (1 worker, 1 thread).")
                print(f"   Version A can only process 1 request at a time, so no concurrency = no rate limiting.")
                print(f"\n   💡 Solution: Test with Version B (multi-worker/thread) to see rate limiting:")
                print(f"      docker-compose -f docker-compose.monitoring.yml up -d")
                print(f"      Then run this test again.")
            else:
                print(f"   Possible reasons:")
                print(f"   1. Container needs restart to pick up blocking=False change")
                print(f"   2. Requests not truly concurrent")
                print(f"   3. Multiple worker processes (each has own semaphore)")
        else:
            print(f"   Possible reasons:")
            print(f"   1. Container needs restart to pick up blocking=False change")
            print(f"   2. Version A has only 1 worker/1 thread (no concurrency)")
            print(f"   3. Try Version B for true concurrency testing")
    
    return results


if __name__ == '__main__':
    import sys
    
    num_requests = 10
    if len(sys.argv) > 1:
        try:
            num_requests = int(sys.argv[1])
        except ValueError:
            print("Usage: python test_rate_limiter_quick.py [num_requests]")
            sys.exit(1)
    
    run_test(num_requests)

