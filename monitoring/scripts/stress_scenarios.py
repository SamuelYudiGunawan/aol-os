#!/usr/bin/env python3
"""
Stress Test Scenarios for PourYourMind Monitoring
==================================================

This script runs various stress test scenarios to demonstrate
different monitoring patterns and alert conditions.

Scenarios:
1. Normal Load - Baseline traffic pattern
2. Traffic Spike - Sudden increase in requests
3. Slow Degradation - Gradually increasing load
4. Error Storm - High error rate simulation
5. Memory Pressure - Memory-intensive requests

Usage:
    python stress_scenarios.py [scenario_name]
    python stress_scenarios.py --list
"""

import argparse
import requests
import threading
import time
import random
import sys

BASE_URL = 'http://localhost:8000'

def scenario_normal_load(duration=120):
    """
    Scenario 1: Normal Load
    Simulates typical production traffic.
    Expected: Stable metrics, no alerts triggered.
    """
    print("\n📊 Scenario: Normal Load")
    print("   Description: Typical production traffic pattern")
    print(f"   Duration: {duration} seconds")
    print("   Expected: Stable metrics, green dashboards\n")
    
    def worker():
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.2, 0.5))
    
    threads = [threading.Thread(target=worker) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    print("✅ Normal load scenario completed")

def scenario_traffic_spike(duration=120, spike_duration=30):
    """
    Scenario 2: Traffic Spike
    Sudden increase in traffic (10x normal).
    Expected: Request rate spike visible in Grafana, possible latency increase.
    """
    print("\n📊 Scenario: Traffic Spike")
    print("   Description: Sudden 10x traffic increase")
    print(f"   Duration: {duration}s total, {spike_duration}s spike")
    print("   Expected: Clear spike in request rate graph\n")
    
    spike_active = threading.Event()
    
    def normal_worker():
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.3, 0.6))
    
    def spike_worker():
        spike_active.wait()
        end_time = time.time() + spike_duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.02, 0.05))
    
    # Start normal traffic
    normal_threads = [threading.Thread(target=normal_worker) for _ in range(3)]
    for t in normal_threads:
        t.start()
    
    # Wait, then trigger spike
    print("   Phase 1: Normal traffic...")
    time.sleep((duration - spike_duration) // 2)
    
    print("   Phase 2: 🚀 SPIKE ACTIVATED!")
    spike_threads = [threading.Thread(target=spike_worker) for _ in range(20)]
    for t in spike_threads:
        t.start()
    spike_active.set()
    
    # Wait for spike to complete
    for t in spike_threads:
        t.join()
    print("   Phase 3: Spike ended, returning to normal...")
    
    for t in normal_threads:
        t.join()
    
    print("✅ Traffic spike scenario completed")

def scenario_slow_degradation(duration=180):
    """
    Scenario 3: Slow Degradation
    Gradually increasing load over time.
    Expected: Rising request rate, increasing latency trend.
    """
    print("\n📊 Scenario: Slow Degradation")
    print("   Description: Gradually increasing load")
    print(f"   Duration: {duration} seconds")
    print("   Expected: Upward trend in load metrics\n")
    
    stop_event = threading.Event()
    current_threads = []
    
    def worker():
        while not stop_event.is_set():
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.05, 0.15))
    
    start_time = time.time()
    end_time = start_time + duration
    phase_duration = duration // 6  # 6 phases
    
    phases = [2, 5, 10, 15, 25, 40]  # Number of threads per phase
    
    for phase, num_threads in enumerate(phases, 1):
        # Add threads for this phase
        while len(current_threads) < num_threads:
            t = threading.Thread(target=worker)
            t.start()
            current_threads.append(t)
        
        print(f"   Phase {phase}/6: {num_threads} concurrent connections")
        time.sleep(phase_duration)
        
        if time.time() >= end_time:
            break
    
    # Stop all threads
    stop_event.set()
    for t in current_threads:
        t.join(timeout=2)
    
    print("✅ Slow degradation scenario completed")

def scenario_error_storm(duration=90):
    """
    Scenario 4: Error Storm
    Requests to error test endpoints to generate 4xx and 5xx errors.
    Expected: Error rate spike, potential alerts triggered.
    """
    print("\n📊 Scenario: Error Storm")
    print("   Description: Generating 4xx and 5xx errors using test endpoints")
    print(f"   Duration: {duration} seconds")
    print("   Expected: Error rate increase, alert may trigger\n")
    
    # Using dedicated test endpoints that return actual errors
    error_endpoints = [
        '/api/test/error-400/',   # Returns 400 Bad Request
        '/api/test/error-500/',   # Returns 500 Internal Server Error
        '/api/test/error-500/',   # More 500s for visibility
        '/api/test/error-500/',   # More 500s for visibility
        '/api/notes/99999/',      # Returns 404 Not Found
    ]
    
    def error_worker():
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                endpoint = random.choice(error_endpoints)
                requests.get(f'{BASE_URL}{endpoint}', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.02, 0.08))
    
    def normal_worker():
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(random.uniform(0.1, 0.2))
    
    # Mix of error and normal traffic (70% errors, 30% normal)
    threads = []
    threads.extend([threading.Thread(target=error_worker) for _ in range(7)])
    threads.extend([threading.Thread(target=normal_worker) for _ in range(3)])
    
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    print("✅ Error storm scenario completed")

def scenario_latency_test(duration=120):
    """
    Scenario 5: Latency Test
    Various request patterns to observe latency distribution.
    Expected: Visible latency percentile differences.
    """
    print("\n📊 Scenario: Latency Distribution Test")
    print("   Description: Various request patterns")
    print(f"   Duration: {duration} seconds")
    print("   Expected: Clear P50/P90/P95/P99 differences\n")
    
    def fast_worker():
        """Rapid-fire small requests"""
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/metrics', timeout=5)
            except:
                pass
            time.sleep(0.01)
    
    def medium_worker():
        """Normal paced requests"""
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(0.1)
    
    def slow_worker():
        """Requests with processing (larger payloads)"""
        end_time = time.time() + duration
        while time.time() < end_time:
            try:
                # Multiple sequential requests
                for _ in range(3):
                    requests.get(f'{BASE_URL}/api/notes/', timeout=5)
            except:
                pass
            time.sleep(0.5)
    
    threads = []
    threads.extend([threading.Thread(target=fast_worker) for _ in range(2)])
    threads.extend([threading.Thread(target=medium_worker) for _ in range(5)])
    threads.extend([threading.Thread(target=slow_worker) for _ in range(3)])
    
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    print("✅ Latency test scenario completed")

def run_all_scenarios():
    """Run all scenarios sequentially with pauses between."""
    scenarios = [
        ("Normal Load", scenario_normal_load, 60),
        ("Traffic Spike", scenario_traffic_spike, 90),
        ("Slow Degradation", scenario_slow_degradation, 120),
        ("Error Storm", scenario_error_storm, 60),
        ("Latency Test", scenario_latency_test, 90),
    ]
    
    print("\n" + "="*60)
    print("🎯 Running All Stress Test Scenarios")
    print("="*60)
    print("\nThis will take approximately 10 minutes.")
    print("Watch Grafana at http://localhost:3001 to see the effects.\n")
    
    for i, (name, func, duration) in enumerate(scenarios, 1):
        print(f"\n{'='*60}")
        print(f"[{i}/{len(scenarios)}] Starting: {name}")
        print("="*60)
        
        func(duration=duration)
        
        if i < len(scenarios):
            print("\n⏸  Cooling down for 30 seconds before next scenario...")
            time.sleep(30)
    
    print("\n" + "="*60)
    print("✅ All scenarios completed!")
    print("="*60)
    print("\nReview the Grafana dashboards to analyze the patterns.")

def main():
    parser = argparse.ArgumentParser(
        description='Stress Test Scenarios for PourYourMind Monitoring'
    )
    
    parser.add_argument(
        'scenario',
        nargs='?',
        choices=['normal', 'spike', 'degradation', 'errors', 'latency', 'all'],
        default='all',
        help='Scenario to run (default: all)'
    )
    
    parser.add_argument(
        '--duration', '-d',
        type=int,
        default=None,
        help='Override default duration for the scenario'
    )
    
    parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='List available scenarios'
    )
    
    args = parser.parse_args()
    
    if args.list:
        print("\nAvailable Scenarios:")
        print("  normal      - Typical production traffic")
        print("  spike       - Sudden 10x traffic increase")
        print("  degradation - Gradually increasing load")
        print("  errors      - High error rate simulation")
        print("  latency     - Latency distribution test")
        print("  all         - Run all scenarios sequentially")
        return
    
    scenario_funcs = {
        'normal': scenario_normal_load,
        'spike': scenario_traffic_spike,
        'degradation': scenario_slow_degradation,
        'errors': scenario_error_storm,
        'latency': scenario_latency_test,
        'all': run_all_scenarios,
    }
    
    if args.scenario in scenario_funcs:
        if args.scenario == 'all':
            run_all_scenarios()
        else:
            kwargs = {'duration': args.duration} if args.duration else {}
            scenario_funcs[args.scenario](**kwargs)
    else:
        print(f"Unknown scenario: {args.scenario}")
        sys.exit(1)

if __name__ == '__main__':
    main()

