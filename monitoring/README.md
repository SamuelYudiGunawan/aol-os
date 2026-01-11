# 📊 PourYourMind Monitoring Stack

## Arsitektur Sistem Monitoring

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           PourYourMind Monitoring                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                    │
│   │   Django    │    │  SvelteKit  │    │  PostgreSQL │                    │
│   │   Backend   │    │  Frontend   │    │   Database  │                    │
│   │  :8000      │    │  :3000      │    │  :5432      │                    │
│   └──────┬──────┘    └─────────────┘    └──────┬──────┘                    │
│          │                                      │                           │
│          │ /metrics                             │                           │
│          │                                      │                           │
│   ┌──────▼──────┐                        ┌──────▼──────┐                   │
│   │  django-    │                        │  postgres-  │                   │
│   │  prometheus │                        │  exporter   │                   │
│   │  (built-in) │                        │  :9187      │                   │
│   └──────┬──────┘                        └──────┬──────┘                   │
│          │                                      │                           │
│          └──────────────┬───────────────────────┘                          │
│                         │                                                   │
│   ┌─────────────┐       │       ┌─────────────┐    ┌─────────────┐         │
│   │   Node      │       │       │   cAdvisor  │    │  Alertmanager│        │
│   │  Exporter   │───────┤───────│  :8080      │    │  (optional)  │        │
│   │  :9100      │       │       └──────┬──────┘    └──────────────┘        │
│   └─────────────┘       │              │                                   │
│                         │              │                                   │
│                  ┌──────▼──────────────▼──────┐                            │
│                  │        Prometheus          │                            │
│                  │        :9090               │                            │
│                  │   - Scrapes metrics        │                            │
│                  │   - Stores time-series     │                            │
│                  │   - Evaluates alerts       │                            │
│                  └──────────────┬─────────────┘                            │
│                                 │                                          │
│                          ┌──────▼──────┐                                   │
│                          │   Grafana   │                                   │
│                          │   :3001     │                                   │
│                          │ - Dashboards│                                   │
│                          │ - Alerts    │                                   │
│                          │ - Analytics │                                   │
│                          └─────────────┘                                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Jalankan Stack Monitoring

```bash
# Dari root project directory
docker-compose -f docker-compose.monitoring.yml up -d
```

### 2. Akses Dashboard

| Service            | URL                           | Credentials   |
| ------------------ | ----------------------------- | ------------- |
| **Grafana**        | http://localhost:3001         | admin / admin |
| **Prometheus**     | http://localhost:9090         | -             |
| **Django Metrics** | http://localhost:8000/metrics | -             |
| **Node Exporter**  | http://localhost:9100/metrics | -             |
| **cAdvisor**       | http://localhost:8080         | -             |
| **Frontend**       | http://localhost:3000         | -             |
| **Backend API**    | http://localhost:8000/api     | -             |

### 3. Stop Stack

```bash
docker-compose -f docker-compose.monitoring.yml down
```

## 📈 Metrik yang Dimonitor

### Metrik Sistem (Node Exporter)

- **CPU Usage** - Penggunaan CPU per core dan total
- **Memory Usage** - RAM used, available, cached
- **Disk Usage** - Space dan I/O per partition
- **Network Traffic** - Bytes in/out per interface
- **Load Average** - 1m, 5m, 15m load
- **System Uptime** - Waktu sistem berjalan

### Metrik Aplikasi Django

- **Request Rate** - Requests per second by method/view
- **Response Latency** - P50, P90, P95, P99 percentiles
- **Error Rate** - 4xx dan 5xx responses
- **Status Codes** - Distribution of HTTP status codes
- **Database Queries** - Queries per second
- **Active Connections** - Database connection pool

### Metrik Container (cAdvisor)

- **Container CPU** - Per-container CPU usage
- **Container Memory** - Per-container memory usage
- **Container Network** - Per-container network I/O
- **Container Disk** - Per-container disk I/O

### Metrik Database (PostgreSQL Exporter)

- **Database Size** - Size per database
- **Active Connections** - Connection count
- **Query Statistics** - Queries executed
- **Replication Lag** - If replication is configured

## 🎨 Grafana Dashboards

### 1. System Overview Dashboard

Visualisasi metrik sistem secara keseluruhan:

- CPU Usage (time series)
- Memory Usage (time series)
- Disk Usage (time series)
- Network Traffic (time series)
- Load Average (stat panels)
- System Uptime

### 2. Django Application Dashboard

Visualisasi performa aplikasi:

- Application Status (UP/DOWN)
- Requests/sec (current)
- P95 Latency (current)
- Error Rate (%)
- Request Rate by Method
- Latency Percentiles
- Response Status Codes
- Database Query Rate
- Request Rate by View/Endpoint

## 🚨 Alert Rules

### Application Alerts

| Alert                 | Condition              | Severity |
| --------------------- | ---------------------- | -------- |
| HighRequestLatency    | P95 > 2s for 5m        | Warning  |
| HighErrorRate         | Error rate > 5% for 5m | Critical |
| DjangoApplicationDown | App unreachable for 1m | Critical |
| HighRequestRate       | > 100 req/s for 2m     | Warning  |

### System Alerts

| Alert               | Condition    | Severity |
| ------------------- | ------------ | -------- |
| HighCPUUsage        | > 80% for 5m | Warning  |
| CriticalCPUUsage    | > 95% for 2m | Critical |
| HighMemoryUsage     | > 80% for 5m | Warning  |
| CriticalMemoryUsage | > 95% for 2m | Critical |
| HighDiskUsage       | > 80% for 5m | Warning  |
| CriticalDiskUsage   | > 95% for 2m | Critical |
| NodeExporterDown    | Down for 1m  | Critical |

## 🔧 Load Testing

Gunakan tools berikut untuk generate traffic dan test monitoring:

### Menggunakan Apache Bench (ab)

```bash
# Install ab (Windows: use WSL or download from Apache)
# 1000 requests, 10 concurrent
ab -n 1000 -c 10 http://localhost:8000/api/notes/
```

### Menggunakan curl loop

```bash
# Generate continuous traffic
while true; do curl -s http://localhost:8000/api/notes/ > /dev/null; sleep 0.1; done
```

### Menggunakan hey (recommended)

```bash
# Install: go install github.com/rakyll/hey@latest
hey -n 1000 -c 50 http://localhost:8000/api/notes/
```

### Menggunakan Python script

```python
import requests
import threading
import time

def make_request():
    while True:
        try:
            requests.get('http://localhost:8000/api/notes/')
        except:
            pass
        time.sleep(0.05)

# Start 10 threads
for _ in range(10):
    t = threading.Thread(target=make_request)
    t.daemon = True
    t.start()

# Run for 5 minutes
time.sleep(300)
```

## 📊 Query Prometheus (PromQL Examples)

### CPU Usage

```promql
100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
```

### Memory Usage

```promql
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100
```

### Request Rate

```promql
sum(rate(django_http_requests_total_by_method_total[1m]))
```

### P95 Latency

```promql
histogram_quantile(0.95, sum(rate(django_http_requests_latency_seconds_by_view_method_bucket[5m])) by (le))
```

### Error Rate

```promql
sum(rate(django_http_responses_total_by_status_view_method{status=~"5.."}[5m]))
/ sum(rate(django_http_responses_total_by_status_view_method[5m])) * 100
```

## 🔍 Troubleshooting

### Prometheus tidak bisa scrape Django metrics

1. Pastikan backend sudah running: `docker logs pym-backend`
2. Test metrics endpoint: `curl http://localhost:8000/metrics`
3. Check Prometheus targets: http://localhost:9090/targets

### Grafana tidak menampilkan data

1. Check datasource: Settings > Data Sources > Prometheus > Test
2. Verify Prometheus URL: http://prometheus:9090
3. Check time range di dashboard

### Node Exporter tidak menampilkan data

1. Verify container running: `docker ps | grep node-exporter`
2. Test metrics: `curl http://localhost:9100/metrics`
3. Check Prometheus targets status

### High memory usage di container

```bash
# Check container stats
docker stats

# Restart specific container
docker-compose -f docker-compose.monitoring.yml restart prometheus
```

## 📁 File Structure

```
monitoring/
├── prometheus/
│   ├── prometheus.yml          # Prometheus configuration
│   └── alerts/
│       ├── application.yml     # Django & database alerts
│       └── system.yml          # System resource alerts
├── grafana/
│   └── provisioning/
│       ├── datasources/
│       │   └── datasources.yml # Prometheus datasource
│       └── dashboards/
│           ├── dashboards.yml  # Dashboard provisioning config
│           └── json/
│               ├── system-overview.json
│               └── django-application.json
└── README.md                   # This file
```

## 🎯 Best Practices

1. **Retention**: Default 15 hari, sesuaikan di prometheus command
2. **Scrape Interval**: 15s adalah balance antara resolution dan load
3. **Alerting**: Set realistic thresholds berdasarkan baseline
4. **Dashboards**: Gunakan auto-refresh 30s untuk real-time monitoring
5. **Resources**: Monitor container resources, adjust limits jika perlu

## 📚 References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [django-prometheus](https://github.com/korfuri/django-prometheus)
- [Node Exporter](https://github.com/prometheus/node_exporter)
- [cAdvisor](https://github.com/google/cadvisor)








