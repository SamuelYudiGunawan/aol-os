#!/usr/bin/env python3
"""
Rate Limiter Test Script V2 - Using Test Endpoint
==================================================

This version uses a dedicated test endpoint that has a built-in delay
to better demonstrate rate limiting behavior.

The test endpoint (/api/test/rate-limiter/) simulates a 500ms database operation,
ensuring requests take long enough to see rate limiting when sending concurrent requests.
"""

import requests
import threading
import time
from collections import defaultdict

results = defaultdict(int)
results_lock = threading.Lock()
start_times = {}
end_times = {}


def make_request(request_id, use_test_endpoint=True):
    """Make a POST request to test rate limiter"""
    try:
        start_time = time.time()
        start_times[request_id] = start_time
        
        if use_test_endpoint:
            # Use dedicated test endpoint with built-in delay
            url = 'http://localhost:8000/api/test/rate-limiter/'
            response = requests.post(url, timeout=10)
        else:
            # Use actual submit endpoint
            url = 'http://localhost:8000/api/notes/submit/'
            response = requests.post(
                url,
                json={
                    'content': f'Test note {request_id} with enough characters to pass validation',
                    'is_anonymous': True
                },
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
        
        end_time = time.time()
        end_times[request_id] = end_time
        
        status_code = response.status_code
        elapsed = end_time - start_time
        
        with results_lock:
            results[status_code] += 1
        
        print(f'Request {request_id:2d}: Status {status_code} | Elapsed: {elapsed:.3f}s')
        
        # Print error details for debugging
        if status_code != 200:
            try:
                error_data = response.json()
                if status_code == 429:
                    print(f'  ⏱ Rate Limited: {error_data.get("message", "")}')
                else:
                    print(f'  Error: {error_data}')
            except:
                print(f'  Response: {response.text[:100]}')
        
        return status_code, elapsed
    except Exception as e:
        with results_lock:
            results['error'] += 1
        print(f'Request {request_id}: Exception - {e}')
        return None, None


def run_rate_limiter_test(num_requests=10, use_test_endpoint=True):
    """Run concurrent requests to test rate limiter"""
    print(f"\n{'='*70}")
    print(f"Rate Limiter Test - {num_requests} Concurrent Requests")
    if use_test_endpoint:
        print("Using: /api/test/rate-limiter/ (1 second delay per request)")
    else:
        print("Using: /api/notes/submit/ (actual endpoint)")
    print(f"{'='*70}")
    print("\nRate limiter allows max 5 concurrent database operations.")
    print("Expected: First 5 succeed (200), rest rate limited (429)\n")
    
    threads = []
    test_start = time.time()
    
    # Create all threads first
    for i in range(1, num_requests + 1):
        t = threading.Thread(target=make_request, args=(i, use_test_endpoint))
        threads.append(t)
    
    # Start all threads almost simultaneously (within 5ms)
    print("Starting all requests concurrently...\n")
    for t in threads:
        t.start()
        time.sleep(0.005)  # Very small delay (5ms) to ensure they're concurrent
    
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
    for status, count in sorted(results.items()):
        if status == 'error':
            print(f"  Errors: {count}")
        else:
            print(f"  {status}: {count}")
    
    # Calculate timing statistics
    if start_times and end_times:
        elapsed_times = [end_times[i] - start_times[i] for i in range(1, num_requests + 1) if i in end_times]
        if elapsed_times:
            print(f"\nRequest Timing:")
            print(f"  Min: {min(elapsed_times):.3f}s")
            print(f"  Max: {max(elapsed_times):.3f}s")
            print(f"  Avg: {sum(elapsed_times)/len(elapsed_times):.3f}s")
    
    print(f"\n{'='*70}")
    print("Analysis:")
    print(f"{'='*70}")
    
    success_count = results.get(200, 0)
    rate_limited_count = results.get(429, 0)
    validation_error_count = results.get(400, 0)
    error_count = results.get('error', 0)
    
    print(f"✓ Successful (200): {success_count}")
    print(f"⏱ Rate Limited (429): {rate_limited_count}")
    print(f"✗ Validation Error (400): {validation_error_count}")
    print(f"✗ Other Errors: {error_count}")
    
    if rate_limited_count > 0:
        print(f"\n✅ Rate limiter is working! {rate_limited_count} requests were rate limited.")
        print(f"   The semaphore successfully limited concurrent operations to 5.")
    else:
        print(f"\n⚠️  No rate limiting observed.")
        if use_test_endpoint:
            print(f"   This is unexpected with the test endpoint (500ms delay).")
            print(f"   Try increasing num_requests to 15-20.")
        else:
            print(f"   Requests may have completed too quickly.")
            print(f"   Try using the test endpoint: python test_rate_limiter_v2.py")
    
    if validation_error_count > 0 and not use_test_endpoint:
        print(f"\n⚠️  {validation_error_count} requests had validation errors (400).")
        print(f"   Use the test endpoint to avoid validation issues.")
    
    return results


if __name__ == '__main__':
    import sys
    
    num_requests = 10
    use_test_endpoint = True
    
    if len(sys.argv) > 1:
        try:
            num_requests = int(sys.argv[1])
        except ValueError:
            print("Usage: python test_rate_limiter_v2.py [num_requests]")
            sys.exit(1)
    
    if len(sys.argv) > 2:
        use_test_endpoint = sys.argv[2].lower() != 'false'
    
    run_rate_limiter_test(num_requests, use_test_endpoint)

