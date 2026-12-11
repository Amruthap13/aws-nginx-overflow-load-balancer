
# Implementation Guide

This guide documents the manual implementation procedure for the AWS Nginx load balancer and monitoring project.

## 1. Project Prerequisites

- AWS account.
- Ubuntu EC2 instances.
- SSH client such as Windows Terminal, PowerShell, or Git Bash.
- AWS EC2 key pair.
- Basic knowledge of Linux commands and networking.

## 2. AWS Infrastructure

Three EC2 instances were deployed:

| Instance | Purpose |
|---|---|
| `vm-lb` | Nginx load balancer and monitoring |
| `vm-app1` | Primary application server |
| `vm-app2` | Backup application server |

### Security Group Configuration

**Load Balancer Security Group**

| Port | Service | Suggested source |
|---|---|---|
| 22 | SSH | Your IP address |
| 80 | HTTP | Intended client networks |
| 3000 | Grafana | Your IP address or trusted network |
| 9090 | Prometheus | Your IP address or trusted network |
| 9093 | Alertmanager | Your IP address or trusted network |

**Application Security Group**

| Port | Service | Suggested source |
|---|---|---|
| 22 | SSH | Your IP address |
| 8080 | Flask application | Load balancer security group |
| 9100 | Node Exporter | Monitoring server/security group |

Restrict management and monitoring ports to trusted sources. Do not expose exporter endpoints publicly.

## 3. Deploy the Flask Application

Perform these steps on both `vm-app1` and `vm-app2`.

Update Ubuntu packages:

```bash
sudo apt update
```

Install Flask and Gunicorn:

```bash
sudo apt install -y python3-flask gunicorn
```

Create the application file:

```bash
nano ~/app.py
```

Use the code in `configuration/app.py`.

Create the systemd service:

```bash
sudo nano /etc/systemd/system/demo-app.service
```

Use the unit file in `configuration/demo-app.service`.

Load and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now demo-app
```

Check the service and test the application:

```bash
sudo systemctl status demo-app --no-pager
curl http://localhost:8080/
```

The application returns the EC2 hostname after approximately two seconds.

## 4. Install Node Exporter

Install Node Exporter on all three EC2 instances:

```bash
sudo apt update
sudo apt install -y prometheus-node-exporter
```

Verify the metrics endpoint locally:

```bash
curl http://localhost:9100/metrics
```

Node Exporter exposes system metrics, including CPU, memory, network and TCP connection information.

## 5. Configure Nginx on the Load Balancer

Perform these steps on `vm-lb`.

Install Nginx:

```bash
sudo apt update
sudo apt install -y nginx
```

Create the load-balancer configuration:

```bash
sudo nano /etc/nginx/conf.d/lb.conf
```

Use `configuration/nginx.conf` as the reference. Replace `APP1_PRIVATE_IP` and `APP2_PRIVATE_IP` with the private IP addresses of the application instances.

Validate and reload Nginx:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Test the load balancer locally:

```bash
curl -i http://localhost/
```

The response includes the upstream address in the `X-Served-By` header when configured as shown.

## 6. Nginx Exporter

The Nginx Prometheus Exporter runs on `vm-lb` and exposes Nginx metrics on port `9113`.

The exporter requires an Nginx status endpoint. Configure the status endpoint according to the exporter setup used on the server, and restrict it to localhost or trusted monitoring sources.

Verify the exporter endpoint:

```bash
curl http://localhost:9113/metrics
```

Look for Nginx connection metrics such as `nginx_connections_active`.

## 7. Configure Prometheus

Install Prometheus and the Alertmanager package if they are not already installed:

```bash
sudo apt update
sudo apt install -y prometheus prometheus-alertmanager
```

Use `configuration/prometheus.yml.example` as a scrape-configuration reference. Replace the application-server private IP placeholders with the actual private IP addresses.

Review the installed Prometheus configuration path before replacing or merging configuration. Validate the configuration:

```bash
sudo promtool check config /etc/prometheus/prometheus.yml
```

Restart Prometheus after applying a valid configuration:

```bash
sudo systemctl restart prometheus
```

Open the targets page:

```text
http://<LB_PUBLIC_IP>:9090/targets
```

Verify that the expected monitoring targets show `UP`.

## 8. Configure Grafana

Start and enable Grafana:

```bash
sudo systemctl enable --now grafana-server
```

Open:

```text
http://<LB_PUBLIC_IP>:3000
```

Add Prometheus as a Grafana data source using this URL when Grafana and Prometheus run on the same VM:

```text
http://localhost:9090
```

Create dashboards to visualise:

- Connections per application VM.
- Active connections at the Nginx load balancer.
- Application-server connection changes during load testing.

## 9. Load Testing with ApacheBench

Install ApacheBench:

```bash
sudo apt update
sudo apt install -y apache2-utils
```

Generate concurrent requests through Nginx:

```bash
ab -n 60 -c 3 http://localhost/
```

Where:

- `-n 60` specifies the total number of requests.
- `-c 3` specifies the concurrency level.

Inspect the Nginx access log:

```bash
sudo tail -n 60 /var/log/nginx/lb.log
```

Count requests by upstream using the log format configured in `nginx.conf`:

```bash
awk '{print $NF}' /var/log/nginx/lb.log | sort | uniq -c
```

Observe the connection metrics in Grafana while the test is running.

**Observed test limitation:** The supplied benchmark screenshot shows failed requests with a response-length mismatch. Record this result accurately and investigate the differing response lengths before reporting the benchmark as fully successful.

## 10. Alert Configuration

The implementation included Prometheus alert rules for:

- `VM1NearConnectionLimit`
- `AppVMHighCPU`
- `VMDown`

The Prometheus Alerts page showed these rules loaded and inactive at the time of the captured screenshot.

The actual alert-rules YAML was not included in the supplied project files. Add the exact deployed rules file if you want to publish the rule definitions; do not substitute an unverified example and claim it is the deployed configuration.

The email configuration template is available at `configuration/alertmanager.yml.example`. Replace placeholders on the server with your own values. Never commit real credentials. Email notification delivery was not verified in the supplied implementation evidence.

## 11. Verification Checklist

- Three EC2 instances visible in the AWS console.
- Flask applications running on the application VMs.
- Nginx listening on port 80.
- Prometheus targets showing `UP`.
- Grafana connected to Prometheus.
- Application-server connection metrics visible in Grafana.
- Nginx active connection metrics visible in Grafana.
- Prometheus alert rules visible on the Alerts page.
- ApacheBench load test and Nginx upstream logs inspected.

## 12. Implementation Limitations

The following tests remain outside the completed implementation:

- Stopping the primary application server to verify automatic failover.
- Verifying Alertmanager email delivery.
- Resolving the response-length failures reported by the benchmark.

## Screenshot Evidence

The implementation screenshots are stored in the repository-level `images/` folder. These links are relative to this guide in `documentation/`.

### AWS Infrastructure

![AWS EC2 running instances](../images/AWS%20EC2%20%E2%80%93%20Running%20Instances%20Overview.jpeg)

### Node Exporter Installation

![Node Exporter installation](../images/node-exporter-installation.jpeg)

### ApacheBench Load Testing

![ApacheBench initial load testing results](../images/ApacheBench%20%E2%80%93%20Initial%20Load%20Testing%20Results.jpeg)

![ApacheBench load test and Nginx upstream distribution](../images/ApacheBench%20%E2%80%93%20Load%20Testing%20and%20Nginx%20Upstream%20Distribution.jpeg)

The captured benchmark reports failed requests; investigate the response-length mismatch before treating the benchmark as a clean pass.

### Prometheus Monitoring

![Prometheus monitoring targets and exporter health](../images/Prometheus%20%E2%80%93%20Monitoring%20Targets%20and%20Exporter%20Health.jpeg)

![Prometheus alert rules configuration](../images/Prometheus%20%E2%80%93%20Alert%20Rules%20Configuration.jpeg)

### Grafana Monitoring

![Grafana Prometheus data source configuration](../images/Grafana%20%E2%80%93%20Prometheus%20Data%20Source%20Configuration.jpeg)

![Grafana initial connections per application VM](../images/Grafana%20%E2%80%93%20Initial%20Connections%20per%20Application%20VM.jpeg)

![Grafana active connections at load balancer](../images/Grafana%20%E2%80%93%20Active%20Connections%20at%20Load%20Balancer.jpeg)

![Grafana connections per application VM during load testing](../images/Grafana%20%E2%80%93%20Connections%20per%20Application%20VM%20During%20Load%20Testing.jpeg)
