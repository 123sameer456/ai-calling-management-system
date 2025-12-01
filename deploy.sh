#!/bin/bash

###############################################################################
# AI Calling Management System - Production Deployment Script
# This script deploys the Flask application as a systemd service
###############################################################################

set -e  # Exit on error

# Configuration
APP_NAME="ai-calling-app"
APP_DIR="/home/ubuntu/apps/ai-calling-management-system"
PORT=5000
WORKERS=4  # Number of Gunicorn workers (adjust based on CPU cores)
LOG_DIR="$APP_DIR/logs"
USER="ubuntu"  # Change if running as different user

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}AI Calling Management System Deployment${NC}"
echo -e "${GREEN}Using systemd service for persistence${NC}"
echo -e "${GREEN}========================================${NC}\n"

# Check if running from correct directory
if [ "$PWD" != "$APP_DIR" ]; then
    echo -e "${YELLOW}Changing to application directory: $APP_DIR${NC}"
    cd "$APP_DIR"
fi

# Create logs directory
echo -e "${GREEN}[1/8]${NC} Creating logs directory..."
mkdir -p "$LOG_DIR"

# Check if .env file exists
echo -e "${GREEN}[2/8]${NC} Checking environment configuration..."
if [ ! -f ".env" ]; then
    echo -e "${RED}ERROR: .env file not found!${NC}"
    echo "Please create a .env file with the following variables:"
    echo "  VAPI_API_KEY=your_api_key"
    echo "  VAPI_ASSISTANT_ID=your_assistant_id"
    echo "  PHONE_NUMBER_ID=your_phone_number_id"
    exit 1
fi
echo -e "  ✓ Environment file found"

# Check Python version
echo -e "${GREEN}[3/9]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: Python3 is not installed!${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo -e "  ✓ Found: $PYTHON_VERSION"

# Create virtual environment
echo -e "${GREEN}[4/9]${NC} Setting up virtual environment..."
VENV_DIR="$APP_DIR/venv"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo -e "  ✓ Virtual environment created"
else
    echo -e "  ✓ Virtual environment already exists"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"
echo -e "  ✓ Virtual environment activated"

# Install/upgrade pip in venv
echo -e "${GREEN}[5/9]${NC} Upgrading pip in virtual environment..."
pip install --upgrade pip --quiet
echo -e "  ✓ pip upgraded"

# Install dependencies in venv
echo -e "${GREEN}[6/9]${NC} Installing Python dependencies..."
if [ -f "requirements" ]; then
    pip install -r requirements --quiet
    pip install gunicorn --quiet
    echo -e "  ✓ Dependencies installed successfully"
else
    echo -e "${RED}ERROR: requirements file not found!${NC}"
    exit 1
fi

# Create systemd service file
echo -e "${GREEN}[7/9]${NC} Creating systemd service..."

SERVICE_FILE="/etc/systemd/system/$APP_NAME.service"

sudo tee "$SERVICE_FILE" > /dev/null <<EOF
[Unit]
Description=AI Calling Management System
After=network.target

[Service]
Type=notify
User=$USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin:/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/gunicorn \\
    --bind 0.0.0.0:$PORT \\
    --workers $WORKERS \\
    --worker-class sync \\
    --timeout 3600 \\
    --access-logfile - \\
    --error-logfile - \\
    --log-level info \\
    app:app
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

echo -e "  ✓ Service file created at $SERVICE_FILE"

# Reload systemd to recognize new service
echo -e "${GREEN}[8/9]${NC} Configuring systemd..."
sudo systemctl daemon-reload
echo -e "  ✓ systemd reloaded"

# Enable service to start on boot
sudo systemctl enable "$APP_NAME" > /dev/null 2>&1
echo -e "  ✓ Service enabled for auto-start on boot"

# Restart the service (stops if running, then starts)
echo -e "${GREEN}[9/9]${NC} Starting application service..."
sudo systemctl restart "$APP_NAME"

# Wait a moment for service to start
sleep 3

# Check service status
if sudo systemctl is-active --quiet "$APP_NAME"; then
    echo -e "\n${GREEN}========================================${NC}"
    echo -e "${GREEN}✓ Deployment Successful!${NC}"
    echo -e "${GREEN}========================================${NC}"
    
    # Get service status
    SERVICE_STATUS=$(sudo systemctl is-active "$APP_NAME")
    
    echo -e "\n${BLUE}Service Information:${NC}"
    echo -e "  Name: $APP_NAME"
    echo -e "  Status: ${GREEN}$SERVICE_STATUS${NC}"
    echo -e "  Port: $PORT"
    echo -e "  Workers: $WORKERS"
    echo -e "  Auto-start on boot: ${GREEN}Enabled${NC}"
    echo -e "  Restart on crash: ${GREEN}Enabled${NC}"
    
    echo -e "\n${BLUE}Application Access:${NC}"
    echo -e "  Local: ${GREEN}http://localhost:$PORT${NC}"
    
    # Get EC2 public IP if available
    PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo "")
    if [ -n "$PUBLIC_IP" ]; then
        echo -e "  Public: ${GREEN}http://$PUBLIC_IP:$PORT${NC}"
        echo -e "  ${YELLOW}Note: Ensure port $PORT is open in AWS Security Group${NC}"
    fi
    
    echo -e "\n${BLUE}View Logs (when needed):${NC}"
    echo -e "  Real-time: ${YELLOW}sudo journalctl -u $APP_NAME -f${NC}"
    echo -e "  Last 50:   ${YELLOW}sudo journalctl -u $APP_NAME -n 50${NC}"
    echo -e "  Since 1h:  ${YELLOW}sudo journalctl -u $APP_NAME --since '1 hour ago'${NC}"
    
    echo -e "\n${BLUE}Service Management Commands:${NC}"
    echo -e "  Status:  ${YELLOW}sudo systemctl status $APP_NAME${NC}"
    echo -e "  Stop:    ${YELLOW}sudo systemctl stop $APP_NAME${NC}"
    echo -e "  Start:   ${YELLOW}sudo systemctl start $APP_NAME${NC}"
    echo -e "  Restart: ${YELLOW}sudo systemctl restart $APP_NAME${NC}"
    echo -e "  Logs:    ${YELLOW}sudo journalctl -u $APP_NAME -f${NC}"
    
    echo -e "\n${BLUE}Quick Actions:${NC}"
    echo -e "  Re-deploy: ${YELLOW}./deploy.sh${NC}"
    echo -e "  View logs: ${YELLOW}sudo journalctl -u $APP_NAME -f${NC}"
    
    echo -e "\n${GREEN}Your app will stay running even after you close the terminal!${NC}"
    echo -e "${GREEN}It will automatically restart on crashes and system reboots.${NC}"
    echo ""
else
    echo -e "\n${RED}========================================${NC}"
    echo -e "${RED}ERROR: Service failed to start!${NC}"
    echo -e "${RED}========================================${NC}\n"
    
    echo -e "${YELLOW}Service status:${NC}"
    sudo systemctl status "$APP_NAME" --no-pager || true
    
    echo -e "\n${YELLOW}Recent logs:${NC}"
    sudo journalctl -u "$APP_NAME" -n 20 --no-pager || true
    
    echo -e "\n${YELLOW}Check logs for details:${NC}"
    echo -e "  sudo journalctl -u $APP_NAME -f"
    exit 1
fi
