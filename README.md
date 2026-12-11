# AWS Nginx Load Balancer with Overflow Handling and Monitoring

A hands-on AWS DevOps project implementing an Nginx-based load balancer with primary-server connection limits, backup-server overflow handling, and monitoring using Prometheus and Grafana.

## Project Overview

This project demonstrates how incoming HTTP traffic can be distributed across two application servers hosted on AWS EC2.

Nginx acts as the central load balancer. The primary application server handles requests up to its configured connection limit. Additional requests can be directed to a backup application server using Nginx's `backup` upstream configuration.

Prometheus collects infrastructure and Nginx metrics, while Grafana provides dashboards for monitoring application-server connections and load-balancer activity.

> Scope note: primary-server connection limiting and backup-server overflow configuration were implemented. Primary-server shutdown/failover testing and email notification delivery were not verified as part of the completed implementation.

## Architecture

![AWS Nginx load balancer architecture](images/00-architecture.svg)

### Infrastructure

The project uses three AWS EC2 instances:

| Instance | Role | Services |
|---|---|---|
| `vm-lb` | Load balancer and monitoring server | Nginx, Prometheus, Alertmanager, Grafana, exporters |
| `vm-app1` | Primary application server | Flask, Gunicorn, Node Exporter |
| `vm-app2` | Backup application server | Flask, Gunicorn, Node Exporter |

### Traffic Flow

1. Users send HTTP requests to the Nginx load balancer on port 80.
2. Nginx forwards requests to the primary application server.
3. The primary server has a configured maximum of two concurrent connections.
4. Additional requests are directed to the backup server when the primary reaches its configured connection limit.
5. When the primary has available capacity, it can handle incoming requests again.

## Technologies Used

| Technology | Purpose |
|---|---|
| AWS EC2 | Hosting the infrastructure |
| Ubuntu Server | Operating system |
| Nginx | Reverse proxy and load balancer |
| Python Flask | Demo web application |
| Gunicorn | Python application server |
| Prometheus | Metrics collection and alert-rule evaluation |
| Node Exporter | System metrics collection |
| Nginx Prometheus Exporter | Nginx metrics collection |
| Grafana | Monitoring dashboards and visualisation |
| Alertmanager | Alert notification management |
| ApacheBench | HTTP load testing |

## Implementation

### 1. AWS Infrastructure Setup

Created three EC2 instances:

- `vm-lb`
- `vm-app1`
- `vm-app2`

Configured AWS Security Groups to control access to the application and monitoring services.

### 2. Application Deployment

Deployed a Python Flask application on both application servers using Gunicorn.

The application introduces a two-second response delay to keep requests active long enough to observe concurrent connections during load testing.

### 3. Nginx Load Balancer Configuration

Configured Nginx on `vm-lb` with:

- Primary server: `vm-app1`
- Backup server: `vm-app2`
- Maximum primary connections: 2
- Backup-server overflow handling
- Upstream request logging

### 4. Monitoring Setup

Installed and configured:

- Node Exporter on all three EC2 instances.
- Nginx Prometheus Exporter on `vm-lb`.
- Prometheus for collecting metrics.
- Grafana for visualising collected metrics.

### 5. Load Testing

Used ApacheBench to generate concurrent HTTP requests against the Nginx load balancer.

```bash
ab -n 60 -c 3 http://localhost/
```

The test was used to observe request handling and traffic distribution between the primary and backup application servers.

### 6. Grafana Dashboards

Configured Grafana with Prometheus as its data source.

Created monitoring panels to visualise:

- TCP connections per application VM.
- Active connections at the Nginx load balancer.
- Changes in application-server connections during load testing.

### 7. Alert Configuration

Configured Prometheus alert rules for:

- `VM1NearConnectionLimit`
- `AppVMHighCPU`
- `VMDown`

The Prometheus Alerts page was used to verify that the alert rules were loaded. All three rules were inactive at the time of the screenshot. Actual email delivery through Alertmanager was not verified.

## Implementation Screenshots

### 1. AWS Infrastructure

![AWS EC2 instances](images/01-aws-ec2-instances.webp)

Three EC2 instances running in AWS.

### 2. Load Testing Setup

![ApacheBench installation](images/02-apachebench-installation.webp)

ApacheBench installation and preparation for HTTP load testing.

### 3. Load Test Results

![ApacheBench load test results](images/03-apachebench-load-test-results.webp)

Benchmark output and Nginx upstream request distribution.

> The displayed benchmark reported failed requests due to response-length mismatches. This result is retained as observed rather than presented as a fully successful benchmark.

### 4. Prometheus Targets

![Prometheus targets](images/04-prometheus-targets.webp)

Prometheus scraping the Nginx exporter, application-server Node Exporters, load-balancer Node Exporter, and Prometheus itself. The screenshot shows the targets as UP.

### 5. Grafana Data Source

![Grafana Prometheus data source](images/05-grafana-prometheus-datasource.webp)

Prometheus configured as the Grafana data source.

### 6. Application Connections — Initial Observation

![Initial connections per application VM](images/06-grafana-connections-initial.webp)

Per-VM TCP connection metrics visualised in Grafana.

### 7. Application Connections — During Load

![Connections per application VM under load](images/07-grafana-connections-under-load.webp)

Changes in connection metrics for the primary and backup application servers during load generation.

### 8. Nginx Active Connections

![Active connections at the load balancer](images/08-grafana-active-connections.webp)

Nginx active connection metrics displayed through Grafana.

### 9. Prometheus Alert Rules

![Prometheus alert rules](images/09-prometheus-alert-rules.webp)

Configured alert rules visible in the Prometheus interface. All three rules were inactive at the time of the screenshot.

## Key Learnings

- Deploying and managing multiple EC2 instances on AWS.
- Configuring Nginx as a reverse proxy and load balancer.
- Understanding upstream server connection limits and backup-server behaviour.
- Deploying Flask applications using Gunicorn and systemd.
- Collecting infrastructure metrics using Node Exporter.
- Integrating Prometheus with Grafana.
- Monitoring application-server connections during load testing.
- Configuring Prometheus alert rules and understanding Alertmanager.

## Current Implementation Scope and Limitations

- Primary-server connection limiting and backup-server overflow configuration are implemented.
- Monitoring targets and Grafana dashboards were verified.
- Prometheus alert rules were configured and visible.
- Actual email alert delivery was not verified.
- Primary-server shutdown and automatic failover were not tested.
- The benchmark reported response-length failures, which require further investigation.
- The load balancer currently runs on a single EC2 instance.

## Future Improvements

- Perform and document primary-server failure and recovery testing.
- Validate email notifications through Alertmanager.
- Investigate and resolve the benchmark response-length mismatches.
- Introduce HTTPS and secure monitoring endpoints.
- Automate infrastructure provisioning using Terraform.
- Improve load-balancer availability by deploying redundant load-balancer instances.

## Repository Structure

```text
aws-nginx-overflow-load-balancer/
├── README.md
├── LICENSE
├── .gitignore
├── images/
│   ├── 00-architecture.svg
│   ├── 01-aws-ec2-instances.webp
│   ├── 02-apachebench-installation.webp
│   ├── 03-apachebench-load-test-results.webp
│   ├── 04-prometheus-targets.webp
│   ├── 05-grafana-prometheus-datasource.webp
│   ├── 06-grafana-connections-initial.webp
│   ├── 07-grafana-connections-under-load.webp
│   ├── 08-grafana-active-connections.webp
│   └── 09-prometheus-alert-rules.webp
└── documentation/
    ├── implementation-guide.md
    └── configuration/
        ├── app.py
        ├── demo-app.service
        ├── nginx.conf
        ├── prometheus.yml.example
        └── alertmanager.yml.example
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
