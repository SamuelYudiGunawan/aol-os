#!/usr/bin/env python3
"""
Rate Limiter Test Script
========================

Tests the semaphore-based rate limiter by making concurrent POST requests.
The rate limiter allows max 5 concurrent database operations.

Expected Results:
- First 5 requests: Should succeed (200) or validation error (400)
- Requests 6-10: Should be rate limited (429) OR succeed if previous requests completed quickly
- Some requests may get 400 if content validation fails (content must be >= 10 chars)
"""

import requests
import threading
import time
from collections import defaultdict

results = defaultdict(int)
results_lock = threading.Lock()


def make_request(request_id):
    """Make a POST request to submit a note"""
    try:
        # Use longer content to pass validation (>= 10 characters)
        response = requests.post(
            'http://localhost:8000/api/notes/submit/',
            json={
                'content': f'Test note number {request_id} with enough characters to pass validation',
                'is_anonymous': True
            },
            timeout=5,
            headers={'Content-Type': 'application/json'}
        )

        status_code = response.status_code
        with results_lock:
            results[status_code] += 1

        print(f'Request {request_id}: Status {status_code}')

        # Print error details for debugging
        if status_code != 200:
            try:
                error_data = response.json()
                print(f'  Error: {error_data}')
            except:
                print(f'  Response: {response.text[:100]}')

        return status_code
    except Exception as e:
        with results_lock:
            results['error'] += 1
        print(f'Request {request_id}: Exception - {e}')
        return None


def run_rate_limiter_test(num_requests=10):
    """Run concurrent requests to test rate limiter"""
    print(f"\n{'='*60}")
    print(f"Rate Limiter Test - {num_requests} Concurrent Requests")
    print(f"{'='*60}")
    print("\nRate limiter allows max 5 concurrent database operations.")
    print("Expected: Some requests succeed (200), some rate limited (429)\n")

    threads = []
    start_time = time.time()

    # Create and start threads - start them all at nearly the same time
    # to ensure true concurrency
    for i in range(1, num_requests + 1):
        t = threading.Thread(target=make_request, args=(i,))
        threads.append(t)

    # Start all threads almost simultaneously
    for t in threads:
        t.start()
        time.sleep(0.01)  # Very small delay to ensure they're concurrent

    # Wait for all threads to complete
    for t in threads:
        t.join()

    elapsed = time.time() - start_time

    # Print summary
    print(f"\n{'='*60}")
    print("Test Results Summary")
    print(f"{'='*60}")
    print(f"Total Requests: {num_requests}")
    print(f"Time Elapsed: {elapsed:.2f} seconds")
    print(f"\nStatus Code Distribution:")
    for status, count in sorted(results.items()):
        if status == 'error':
            print(f"  Errors: {count}")
        else:
            print(f"  {status}: {count}")

    print(f"\n{'='*60}")
    print("Analysis:")
    print(f"{'='*60}")

    success_count = results.get(200, 0)
    rate_limited_count = results.get(429, 0)
    validation_error_count = results.get(400, 0)
    error_count = results.get('error', 0)

    print(f"✓ Successful (200): {success_count}")
    print(f"⏱ Rate Limited (429): {rate_limited_count}")
    print(f"✗ Validation Error (400): {validation_error_count}")
    print(f"✗ Other Errors: {error_count}")

    if rate_limited_count > 0:
        print(
            f"\n✅ Rate limiter is working! {rate_limited_count} requests were rate limited.")
    else:
        print(f"\n⚠️  No rate limiting observed. This could mean:")
        print(f"   - Requests completed too quickly (all finished before hitting limit)")
        print(f"   - Rate limiter semaphore allows more than 5 concurrent operations")
        print(f"   - Try increasing num_requests or adding delays in requests")

    if validation_error_count > 0:
        print(
            f"\n⚠️  {validation_error_count} requests had validation errors (400).")
        print(f"   This is normal if content doesn't meet requirements (>= 10 characters).")

    return results


if __name__ == '__main__':
    import sys

    num_requests = 10
    if len(sys.argv) > 1:
        try:
            num_requests = int(sys.argv[1])
        except ValueError:
            print("Usage: python test_rate_limiter.py [num_requests]")
            sys.exit(1)

    run_rate_limiter_test(num_requests)
