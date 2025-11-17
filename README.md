# AI Calling Management System - Deployment Guide

## Overview
This is a Flask-based web application for managing AI-powered calling campaigns using VAPI API. The application provides a dashboard for monitoring calls, viewing call details, and initiating both single and bulk calling campaigns.

## Features
- 📊 **Dashboard**: View call statistics, metrics, and recent activity
- 📞 **Call Management**: View detailed call logs with transcripts and recordings
- 🚀 **Single Call**: Initiate individual outbound calls
- 📁 **Bulk Calling**: Upload CSV files to initiate multiple calls
- 📈 **Analytics**: Track call costs, durations, success rates, and end reasons

---

## Deployment Information

### Server Details
- **Platform**: Ubuntu EC2 Instance
- **Application Port**: `5000`
- **Application Directory**: `/home/ubuntu/apps/ai-calling-management-system`
- **Service Manager**: systemd (Linux system service)
- **Process Manager**: Gunicorn (Production WSGI Server)
- **Workers**: 4 (configurable in deploy.sh)
- **Auto-restart**: Enabled (on crash and system reboot)

### Prerequisites
- Python 3.x
- pip (Python package manager)
- Active internet connection for API calls
- VAPI API credentials

---

## Initial Setup

### 1. Environment Configuration
Before deploying, create a `.env` file in the application directory with your VAPI credentials:

```bash
VAPI_API_KEY=your_vapi_api_key_here
VAPI_ASSISTANT_ID=your_assistant_id_here
PHONE_NUMBER_ID=your_phone_number_id_here
```

**Security Note**: Never commit the `.env` file to version control!

### 2. AWS Security Group Configuration
To access the application, configure your EC2 Security Group:

1. Go to AWS EC2 Console → Security Groups
2. Select your instance's security group
3. Add Inbound Rule:
   - **Type**: Custom TCP
   - **Port**: 5000
   - **Source**: Your IP or 0.0.0.0/0 (for public access)
   - **Description**: AI Calling App

### 3. Elastic IP Setup (Recommended)
For production use with fixed API endpoints:

1. **Allocate Elastic IP**:
   - Go to EC2 Console → Elastic IPs
   - Click "Allocate Elastic IP address"
   - Click "Allocate"

2. **Associate with Instance**:
   - Select the new Elastic IP
   - Actions → Associate Elastic IP address
   - Select your EC2 instance
   - Click "Associate"

3. **Access Application**:
   - Your app will be available at: `http://YOUR_ELASTIC_IP:5000`
   - This IP remains constant even after instance restarts

---

## Deployment

### Deploy/Start the Application
```bash
cd /home/ubuntu/apps/ai-calling-management-system
chmod +x deploy.sh
./deploy.sh
```

The deployment script will:
1. ✓ Create necessary directories
2. ✓ Verify environment configuration
3. ✓ Check Python installation
4. ✓ Install/update dependencies
5. ✓ Create systemd service
6. ✓ Enable auto-start on boot
7. ✓ Start the application with Gunicorn
8. ✓ Display access URLs and management commands

**Important**: The app runs as a **systemd service**, which means:
- ✅ Stays running even after you close the terminal
- ✅ Automatically restarts if it crashes
- ✅ Automatically starts on system reboot
- ✅ Proper process management with systemctl

---

## Application Management

### Check Application Status
```bash
# Check service status (recommended)
sudo systemctl status ai-calling-app

# Check if service is running
sudo systemctl is-active ai-calling-app

# Check if service is enabled for auto-start
sudo systemctl is-enabled ai-calling-app

# Check port usage
ss -tuln | grep :5000

# Check process details
ps aux | grep gunicorn
```

### View Application Logs

**Note**: Logs are stored in systemd journal only (not on disk). View them anytime when needed.

#### Real-time Log Monitoring
```bash
# Real-time logs (all output)
sudo journalctl -u ai-calling-app -f

# Real-time with timestamp
sudo journalctl -u ai-calling-app -f --since now
```

#### View Recent Logs
```bash
# Last 50 entries
sudo journalctl -u ai-calling-app -n 50

# Last 100 entries
sudo journalctl -u ai-calling-app -n 100

# Today's logs
sudo journalctl -u ai-calling-app --since today

# Last hour
sudo journalctl -u ai-calling-app --since "1 hour ago"

# Last 30 minutes
sudo journalctl -u ai-calling-app --since "30 minutes ago"
```

#### Search Logs
```bash
# Search for errors
sudo journalctl -u ai-calling-app | grep -i error

# Search for specific call ID
sudo journalctl -u ai-calling-app | grep "call_id_here"

# Search for specific status code
sudo journalctl -u ai-calling-app | grep "200"

# View between specific times
sudo journalctl -u ai-calling-app --since "2024-11-17 10:00" --until "2024-11-17 12:00"
```

#### Export Logs (if needed)
```bash
# Save last 100 entries to file
sudo journalctl -u ai-calling-app -n 100 > /tmp/app-logs.txt

# Save today's logs
sudo journalctl -u ai-calling-app --since today > /tmp/today-logs.txt
```

### Restart Application
```bash
# Quick restart (recommended)
sudo systemctl restart ai-calling-app

# Or re-deploy (updates code + restarts)
cd /home/ubuntu/apps/ai-calling-management-system
./deploy.sh
```

### Stop Application
```bash
# Stop service
sudo systemctl stop ai-calling-app

# Disable auto-start (if needed)
sudo systemctl disable ai-calling-app
```

### Start Application
```bash
# Start service
sudo systemctl start ai-calling-app

# Enable auto-start on boot
sudo systemctl enable ai-calling-app
```

### Reload Configuration (without downtime)
```bash
# Reload without restarting
sudo systemctl reload ai-calling-app
```

---

## Accessing the Application

### Local Access (from EC2 instance)
```bash
curl http://localhost:5000
```

### Remote Access

#### Using Public IP
```bash
# Get your instance's public IP
curl http://169.254.169.254/latest/meta-data/public-ipv4

# Access in browser
http://YOUR_PUBLIC_IP:5000
```

#### Using Elastic IP (Recommended)
```
http://YOUR_ELASTIC_IP:5000
```

### Application URLs
- **Dashboard**: `http://YOUR_IP:5000/`
- **Calls List**: `http://YOUR_IP:5000/calls`
- **Make Call**: `http://YOUR_IP:5000/calling`
- **API Endpoint**: `http://YOUR_IP:5000/api/calls`

---

## Troubleshooting

### Application Won't Start

**Check environment variables:**
```bash
cat .env
# Verify all three required variables are set
```

**Check port availability:**
```bash
ss -tuln | grep :5000
# If port is in use, either free it or change port in deploy.sh
```

**Check dependencies:**
```bash
pip3 list | grep -E "Flask|gunicorn|requests|python-dotenv"
```

### Application Crashes

**Check error logs:**
```bash
tail -n 50 logs/error.log
```

**Check system resources:**
```bash
free -h  # Memory usage
df -h    # Disk space
top      # CPU usage
```

**Verify API credentials:**
```bash
# Test API connectivity
python3 -c "import requests; print(requests.get('https://api.vapi.ai/v2/call', headers={'Authorization': 'Bearer YOUR_KEY'}).status_code)"
```

### Cannot Access from Browser

**Verify application is running:**
```bash
curl http://localhost:5000
```

**Check Security Group:**
- Ensure port 5000 is open in AWS Security Group inbound rules

**Check firewall (if enabled):**
```bash
sudo ufw status
# If active, allow port: sudo ufw allow 5000
```

### Slow Performance

**Increase Gunicorn workers:**
Edit `deploy.sh` and increase `WORKERS` variable (recommended: 2x CPU cores)

**Check API rate limits:**
Monitor logs for API throttling errors

**Monitor system resources:**
```bash
htop  # Install with: sudo apt install htop
```

---

## Performance Optimization

### Recommended Gunicorn Configuration
For better performance, adjust workers based on server specs:
- **Formula**: `workers = (2 x CPU_cores) + 1`
- **Example**: For 2 CPU cores → 5 workers

Edit in `deploy.sh`:
```bash
WORKERS=5  # Adjust based on your instance
```

### Caching (Future Enhancement)
Consider implementing Redis caching for frequently accessed call data.

---

## Maintenance

### Update Application Code
```bash
cd /home/ubuntu/apps/ai-calling-management-system
git pull  # If using Git
./deploy.sh  # Restart with new code
```

### Update Dependencies
```bash
pip3 install -r requirements --upgrade
./deploy.sh
```

### Backup
```bash
# Backup database/logs
tar -czf backup-$(date +%Y%m%d).tar.gz logs/ .env

# Download backup (from local machine)
scp ubuntu@YOUR_IP:/home/ubuntu/apps/ai-calling-management-system/backup-*.tar.gz .
```

### Log Rotation
Create a log rotation config to prevent logs from growing too large:
```bash
sudo nano /etc/logrotate.d/ai-calling-app
```

Add:
```
/home/ubuntu/apps/ai-calling-management-system/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
}
```

---

## Security Best Practices

1. **Environment Variables**: Never expose `.env` file publicly
2. **API Keys**: Rotate API keys regularly
3. **Security Group**: Restrict inbound rules to specific IPs when possible
4. **SSL/TLS**: Consider using Nginx reverse proxy with SSL certificate
5. **Updates**: Keep system and Python packages updated
6. **Monitoring**: Set up CloudWatch alarms for instance health

---

## System Requirements

### Minimum
- **CPU**: 1 vCPU
- **RAM**: 1 GB
- **Disk**: 5 GB
- **Python**: 3.7+

### Recommended
- **CPU**: 2 vCPUs
- **RAM**: 2-4 GB
- **Disk**: 10 GB
- **Python**: 3.9+

---

## API Integration

The application integrates with VAPI API endpoints:
- **Get Calls**: `https://api.vapi.ai/v2/call`
- **Create Call**: `https://api.vapi.ai/call`

Ensure your VAPI account has:
- Valid API key with proper permissions
- Active assistant configured
- Phone number ID set up

---

## Support & Resources

### Useful Commands Quick Reference
```bash
# Deploy/Restart
./deploy.sh

# Check status
sudo systemctl status ai-calling-app

# Start/Stop/Restart
sudo systemctl start ai-calling-app
sudo systemctl stop ai-calling-app
sudo systemctl restart ai-calling-app

# View logs (real-time)
sudo journalctl -u ai-calling-app -f

# Get Public IP
curl http://169.254.169.254/latest/meta-data/public-ipv4
```

### File Locations
- **Application**: `/home/ubuntu/apps/ai-calling-management-system/app.py`
- **Config**: `/home/ubuntu/apps/ai-calling-management-system/.env`
- **Service File**: `/etc/systemd/system/ai-calling-app.service`
- **Logs**: View with `sudo journalctl -u ai-calling-app` (stored in systemd journal, not on disk)

---

## License & Credits

This application uses:
- **Flask** - Web framework
- **Gunicorn** - WSGI HTTP Server
- **VAPI API** - AI calling service
- **Bootstrap** - UI framework (if applicable)

---

**Last Updated**: November 2025  
**Deployment Script Version**: 1.0

