
# AWS Nginx Load Balancer with Overflow Handling and Monitoring

A hands-on AWS DevOps project implementing an Nginx-based load balancer with primary-server connection limits, backup-server overflow handling, and monitoring using Prometheus and Grafana.

## Project Overview

This project demonstrates how incoming HTTP traffic can be distributed across two application servers hosted on AWS EC2.

Nginx acts as the central load balancer. The primary application server handles requests up to its configured connection limit. Additional requests can be directed to a backup application server using Nginx's `backup` upstream configuration.

Prometheus collects infrastructure and Nginx metrics, while Grafana provides dashboards for monitoring application-server connections and load-balancer activity.

> Scope note: primary-server connection limiting and backup-server overflow configuration were implemented. Primary-server shutdown/failover testing and email notification delivery were not verified as part of the completed implementation.

## Architecture

![AWS Nginx load balancer architecture](images/architecture.png)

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

The screenshots below are stored in the repository's `images/` directory. The image links use URL-encoded filenames so that spaces and the en dash in the uploaded names work correctly on GitHub.

### 1. AWS EC2 Infrastructure

![AWS EC2 running instances](images/AWS%20EC2%20%E2%80%93%20Running%20Instances%20Overview.jpeg)

Three EC2 instances running in AWS: the load balancer, primary application VM, and backup application VM.

### 2. Node Exporter Installation

![Node Exporter installation on application VM](images/node-exporter-installation.jpeg)

Terminal output showing installation of the Node Exporter package and its systemd service on an application VM.

### 3. Initial ApacheBench Load Test

![ApacheBench initial load testing results](images/ApacheBench%20%E2%80%93%20Initial%20Load%20Testing%20Results.jpeg)

Initial ApacheBench run used to generate concurrent HTTP requests against the Nginx load balancer.

### 4. ApacheBench Load Test and Nginx Upstream Distribution

![ApacheBench load test and Nginx upstream distribution](images/ApacheBench%20%E2%80%93%20Load%20Testing%20and%20Nginx%20Upstream%20Distribution.jpeg)

Benchmark output followed by counts from the Nginx access log, showing how requests were distributed between upstream application servers.

> The benchmark output reports failed requests. Keep this result as observed; do not describe the benchmark as fully successful until the response-length mismatch has been investigated.

### 5. Prometheus Monitoring Targets

![Prometheus monitoring targets and exporter health](images/Prometheus%20%E2%80%93%20Monitoring%20Targets%20and%20Exporter%20Health.jpeg)

Prometheus targets page showing the Nginx exporter, Node Exporters, and Prometheus target as UP.

### 6. Grafana Prometheus Data Source

![Grafana Prometheus data source configuration](images/Grafana%20%E2%80%93%20Prometheus%20Data%20Source%20Configuration.jpeg)

Prometheus configured as the Grafana data source.

### 7. Grafana Initial Application Connections

![Grafana initial connections per application VM](images/Grafana%20%E2%80%93%20Initial%20Connections%20per%20Application%20VM.jpeg)

Baseline TCP connection metrics for the application VMs before the load-test activity shown in the later dashboard screenshot.

### 8. Grafana Active Connections at the Load Balancer

![Grafana active connections at load balancer](images/Grafana%20%E2%80%93%20Active%20Connections%20at%20Load%20Balancer.jpeg)

Active Nginx connection metrics displayed in Grafana.

### 9. Grafana Application Connections During Load Testing

![Grafana connections per application VM during load testing](images/Grafana%20%E2%80%93%20Connections%20per%20Application%20VM%20During%20Load%20Testing.jpeg)

Connection metrics for the primary and backup application VMs while concurrent requests are being generated.

### 10. Prometheus Alert Rules

![Prometheus alert rules configuration](images/Prometheus%20%E2%80%93%20Alert%20Rules%20Configuration.jpeg)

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
├── images/
│   ├── architecture.png
│   ├── AWS EC2 – Running Instances Overview.jpeg
│   ├── node-exporter-installation.jpeg
│   ├── ApacheBench – Initial Load Testing Results.jpeg
│   ├── ApacheBench – Load Testing and Nginx Upstream Distribution.jpeg
│   ├── Prometheus – Monitoring Targets and Exporter Health.jpeg
│   ├── Grafana – Prometheus Data Source Configuration.jpeg
│   ├── Grafana – Initial Connections per Application VM.jpeg
│   ├── Grafana – Active Connections at Load Balancer.jpeg
│   ├── Grafana – Connections per Application VM During Load Testing.jpeg
│   └── Prometheus – Alert Rules Configuration.jpeg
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
