# Self-Healing ETL Dashboard Guide

## 🚀 Dashboard is Running!

**URL**: http://127.0.0.1:8051/  
**Status**: ✅ Active and Running

## Dashboard Features

### 1. Live System Status
- **Current Status**: Healthy ✅
- **Last Update**: ETL pipeline completed successfully
- Real-time health monitoring
- Color-coded status indicators:
  - Blue background = Healthy
  - Red background = Issues detected

### 2. Trust Score Visualization
- **Current Score**: 100.0/100
- Interactive graph showing trust score trends
- Component breakdown:
  - Data Quality: 100.0%
  - Anomaly Detection: 100.0%
  - Schema Stability: 100.0%
  - Compliance: 100.0%

### 3. Experiment Tracking
- **Latest Experiment**: d5d0a9d6f2
- Bar chart showing tagged pipeline runs
- Tracks all ETL executions with unique IDs

### 4. Real-Time Notifications
- Success messages for completed pipelines
- Error alerts for any issues
- Timestamped event feed
- Auto-refresh every 10 seconds

## How to Use the Dashboard

### Access the Dashboard
1. **Browser**: Open http://127.0.0.1:8051/ in any web browser
2. **Batch File**: Run `open_dashboard.bat` to auto-open

### Dashboard Layout

```
┌─────────────────────────────────────┐
│  🧠 Self-Healing ETL Dashboard      │
├─────────────────────────────────────┤
│  Status Box                         │
│  [Healthy/Unhealthy + Message]      │
├─────────────────────────────────────┤
│  📊 Trust Score Over Time           │
│  [Interactive Line Graph]           │
├─────────────────────────────────────┤
│  📈 Experiment Tracking             │
│  [Bar Chart of Tagged Runs]         │
├─────────────────────────────────────┤
│  📢 Notifications                   │
│  • Success: Pipeline completed      │
│  • Error: Data format issues        │
└─────────────────────────────────────┘
```

## Data Sources

The dashboard reads from JSON log files:
- `data/logs/dev/health_status.json` - System health
- `data/logs/dev/trust_scores.json` - Trust score history
- `data/logs/audit/experiment_tags.json` - Experiment tracking
- `data/logs/dev/ui_notifications.json` - Event notifications

## Dashboard Commands

### Start Dashboard
```bash
# Direct Python
python dashboard/app.py

# Via start script
python scripts/start_pipeline.py --mode dashboard

# Run pipeline + dashboard
python scripts/start_pipeline.py --mode both
```

### Stop Dashboard
Press `Ctrl+C` in the terminal where dashboard is running

## Features in Action

### Current Dashboard Data

**Health Status History**:
- ✅ 09:37:44 - Data format issue detected (recovered)
- ✅ 09:39:50 - Pipeline completed successfully

**Trust Score Trend**:
- 09:30:00 - Score: 95.5
- 09:35:00 - Score: 97.2
- 09:39:00 - Score: 100.0 (Current)

**Latest Experiment**:
- ID: d5d0a9d6f2
- Status: Complete
- Output: data/processed/compliant_output.csv

## Advanced Features

### Auto-Refresh
- Dashboard updates every 10 seconds automatically
- No manual refresh needed
- Real-time monitoring of pipeline status

### Interactive Charts
- Hover over data points for details
- Zoom in/out on graphs
- Pan across time ranges
- Export charts as images

### Responsive Design
- Works on all screen sizes
- Mobile-friendly interface
- Optimized for monitoring displays

## Customization

### Modify Refresh Rate
Edit `dashboard/app.py` line 47:
```python
dcc.Interval(id="refresh", interval=10*1000)  # Change 10 to desired seconds
```

### Add Custom Metrics
1. Create new JSON log file in `data/logs/`
2. Add reading logic in `app.py`
3. Create new graph component
4. Add to layout and callback

### Change Color Scheme
Modify style dictionaries in `app.py`:
```python
style={"backgroundColor": "#ddf"}  # Change colors here
```

## Troubleshooting

### Dashboard Won't Start
- Check if port 8051 is available
- Verify Dash is installed: `pip install dash plotly`
- Check Python version: 3.10.x required

### No Data Displayed
- Run pipeline first: `python scripts/start_pipeline.py --mode pipeline`
- Check log files exist in `data/logs/dev/`
- Verify JSON format is valid

### Graphs Not Updating
- Check auto-refresh is enabled
- Verify log files are being written
- Clear browser cache

## Integration with Pipeline

The dashboard automatically integrates with the pipeline:
1. Pipeline writes to log files
2. Dashboard reads logs every 10 seconds
3. Updates visualizations in real-time
4. No manual intervention needed

## Security Notes

- Dashboard runs locally (127.0.0.1)
- No external access by default
- For production, add authentication
- Use HTTPS for remote access

---
*Dashboard is live at http://127.0.0.1:8051/*