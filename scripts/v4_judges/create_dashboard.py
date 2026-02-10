#!/usr/bin/env python3
"""
V4 Judge1 HTML Dashboard - Interactive Visualizations
Creates an interactive HTML dashboard from evaluation results
"""

import json
import csv
from pathlib import Path

results_dir = Path(__file__).parent / "results"
output_dir = results_dir / "visualizations"
output_dir.mkdir(exist_ok=True)

# ============================================================================
# LOAD DATA FROM CSV
# ============================================================================

patients = []
models_data = {}  # model -> {patient -> scores}

with open(results_dir / "judge1_metrics_summary.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        model = row['Model']
        patient = row['Patient']
        
        if patient not in patients:
            patients.append(patient)
        
        if model not in models_data:
            models_data[model] = {}
        
        models_data[model][patient] = {
            'overall': float(row['Overall_Score']),
            'language': float(row['Language_Coherence']),
            'engagement': float(row['Engagement_Quality']),
            'fidelity': float(row['Profile_Fidelity']),
            'windows': int(row['Windows_Evaluated']),
            'recommendation': row['Recommendation']
        }

patients_sorted = sorted([p for p in patients if p.startswith('Patient_')], 
                        key=lambda x: int(x.split('_')[1]))

print(f"Data loaded: {len(patients_sorted)} patients across {len(models_data)} models")

# ============================================================================
# GENERATE HTML DASHBOARD
# ============================================================================

html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Judge1 Evaluation Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
            padding: 40px;
        }
        
        h1 {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 30px;
            font-size: 2.5em;
        }
        
        .summary-section {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        
        .summary-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }
        
        .summary-card h3 {
            font-size: 0.9em;
            opacity: 0.9;
            margin-bottom: 10px;
        }
        
        .summary-card .score {
            font-size: 2.5em;
            font-weight: bold;
            margin: 10px 0;
        }
        
        .summary-card .recommendation {
            font-size: 0.9em;
            opacity: 0.8;
            margin-top: 10px;
        }
        
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }
        
        .chart-container {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
            position: relative;
            height: 400px;
        }
        
        .chart-container h3 {
            margin-bottom: 20px;
            color: #2c3e50;
            text-align: center;
        }
        
        .chart-container canvas {
            max-height: 350px;
        }
        
        .table-container {
            overflow-x: auto;
            margin-bottom: 40px;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        }
        
        th {
            background: #2c3e50;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }
        
        td {
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }
        
        tr:hover {
            background: #f5f5f5;
        }
        
        .score-good {
            background: #d4edda;
            color: #155724;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: 600;
        }
        
        .score-acceptable {
            background: #fff3cd;
            color: #856404;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: 600;
        }
        
        .score-poor {
            background: #f8d7da;
            color: #721c24;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: 600;
        }
        
        .footer {
            text-align: center;
            color: #666;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
        }
        
        .patient-section {
            margin-bottom: 40px;
            page-break-inside: avoid;
        }
        
        .patient-title {
            font-size: 1.5em;
            margin: 30px 0 20px 0;
            color: #2c3e50;
            padding-left: 20px;
            border-left: 5px solid #667eea;
        }
        
        .patient-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .model-card {
            background: white;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        
        .model-card.eeyore {
            border-left: 5px solid #E74C3C;
        }
        
        .model-card.gpt {
            border-left: 5px solid #3498DB;
        }
        
        .model-card.llama {
            border-left: 5px solid #2ECC71;
        }
        
        .model-card h4 {
            margin-bottom: 10px;
            color: #2c3e50;
        }
        
        .model-card .overall {
            font-size: 2em;
            font-weight: bold;
            margin: 15px 0;
        }
        
        @media (max-width: 1024px) {
            .charts-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Judge1 Evaluation Dashboard</h1>
        <p style="text-align: center; color: #666; margin-bottom: 30px;">
            Comprehensive assessment of patient conversation fidelity across 3 models and 10 patients
        </p>
        
        <!-- Summary Cards -->
        <div class="summary-section" id="summaryCards"></div>
        
        <!-- Charts -->
        <div class="charts-grid">
            <div class="chart-container">
                <h3>📊 Overall Scores by Model</h3>
                <canvas id="overallChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>📈 Component Metrics</h3>
                <canvas id="metricsChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>🎯 Recommendations Distribution</h3>
                <canvas id="recommendationChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>📋 Fidelity Scores by Patient</h3>
                <canvas id="patientChart"></canvas>
            </div>
        </div>
        
        <!-- Patient Level Table -->
        <h2 style="margin-top: 40px; margin-bottom: 20px; color: #2c3e50;">📋 Detailed Results Table</h2>
        <div class="table-container">
            <table id="resultsTable">
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Patient</th>
                        <th>Overall Score</th>
                        <th>Language</th>
                        <th>Engagement</th>
                        <th>Fidelity</th>
                        <th>Recommendation</th>
                    </tr>
                </thead>
                <tbody id="tableBody"></tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>✨ Judge1 Fidelity Evaluation | Generated on 2026-02-10 | Rolling Window Approach</p>
        </div>
    </div>
    
    <script>
        // Data loaded from server
        const modelsData = """ + json.dumps(models_data) + """;
        const patientsSorted = """ + json.dumps(patients_sorted) + """;
        
        // Color scheme
        const colors = {
            'Eeyore': 'rgb(231, 76, 60)',
            'GPT-5.2': 'rgb(52, 152, 219)',
            'Llama 3.1 70B': 'rgb(46, 204, 113)'
        };
        
        const bgColors = {
            'Eeyore': 'rgba(231, 76, 60, 0.1)',
            'GPT-5.2': 'rgba(52, 152, 219, 0.1)',
            'Llama 3.1 70B': 'rgba(46, 204, 113, 0.1)'
        };
        
        // Helper function to get color class
        function getScoreClass(score) {
            if (score >= 0.75) return 'score-good';
            if (score >= 0.55) return 'score-acceptable';
            return 'score-poor';
        }
        
        // Generate summary cards
        function generateSummaryCards() {
            const container = document.getElementById('summaryCards');
            const models = Object.keys(modelsData);
            
            models.forEach(model => {
                const scores = Object.values(modelsData[model])
                    .map(p => p.overall)
                    .filter(s => s);
                
                if (scores.length === 0) return;
                
                const mean = scores.reduce((a, b) => a + b, 0) / scores.length;
                const min = Math.min(...scores);
                const max = Math.max(...scores);
                
                // Count recommendations
                const recs = Object.values(modelsData[model])
                    .map(p => p.recommendation);
                const recommended = recs.filter(r => r.includes('RECOMMENDED')).length;
                
                const card = document.createElement('div');
                card.className = 'summary-card';
                card.innerHTML = `
                    <h3>${model}</h3>
                    <div class="score">${mean.toFixed(3)}</div>
                    <div style="font-size: 0.85em; opacity: 0.85;">
                        Min: ${min.toFixed(3)} | Max: ${max.toFixed(3)}
                    </div>
                    <div class="recommendation">
                        ${recommended}/10 RECOMMENDED
                    </div>
                `;
                container.appendChild(card);
            });
        }
        
        // Generate Overall Scores Chart
        function generateOverallChart() {
            const ctx = document.getElementById('overallChart').getContext('2d');
            const models = Object.keys(modelsData);
            const datasets = [];
            
            models.forEach(model => {
                const scores = patientsSorted.map(p => 
                    (modelsData[model][p]?.overall || 0).toFixed(3)
                );
                
                datasets.push({
                    label: model,
                    data: scores,
                    borderColor: colors[model],
                    backgroundColor: bgColors[model],
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true
                });
            });
            
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: patientsSorted,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'top' }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 1.0,
                            ticks: { callback: v => v.toFixed(2) }
                        }
                    }
                }
            });
        }
        
        // Generate Metrics Chart
        function generateMetricsChart() {
            const ctx = document.getElementById('metricsChart').getContext('2d');
            const models = Object.keys(modelsData);
            const metrics = ['overall', 'language', 'engagement', 'fidelity'];
            const metricLabels = ['Overall', 'Language', 'Engagement', 'Fidelity'];
            
            const datasets = models.map((model, idx) => {
                const avgScores = metrics.map(metric => {
                    const scores = Object.values(modelsData[model])
                        .map(p => p[metric])
                        .filter(s => s !== undefined);
                    return (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(3);
                });
                
                return {
                    label: model,
                    data: avgScores,
                    backgroundColor: colors[model],
                    borderColor: colors[model],
                    borderWidth: 2
                };
            });
            
            new Chart(ctx, {
                type: 'radar',
                data: {
                    labels: metricLabels,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        r: {
                            beginAtZero: true,
                            max: 1.0
                        }
                    }
                }
            });
        }
        
        // Generate Recommendation Chart
        function generateRecommendationChart() {
            const ctx = document.getElementById('recommendationChart').getContext('2d');
            const models = Object.keys(modelsData);
            
            const datasets = [];
            const recTypes = ['RECOMMENDED', 'ACCEPTABLE', 'POOR', 'REJECT'];
            const recColors = ['rgb(46, 204, 113)', 'rgb(243, 156, 18)', 'rgb(231, 76, 60)', 'rgb(192, 57, 43)'];
            
            models.forEach(model => {
                const counts = recTypes.map(rec => {
                    const recs = Object.values(modelsData[model])
                        .map(p => p.recommendation);
                    return recs.filter(r => r.includes(rec)).length;
                });
                
                datasets.push({
                    label: model,
                    data: counts,
                    backgroundColor: [colors[model]],
                    borderColor: colors[model],
                    borderWidth: 2
                });
            });
            
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: recTypes,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: { beginAtZero: true, max: 10 }
                    }
                }
            });
        }
        
        // Generate Patient Chart
        function generatePatientChart() {
            const ctx = document.getElementById('patientChart').getContext('2d');
            const models = Object.keys(modelsData);
            
            const datasets = models.map(model => ({
                label: model,
                data: patientsSorted.map(p => parseFloat(modelsData[model][p]?.fidelity || 0).toFixed(3)),
                backgroundColor: colors[model],
                borderColor: colors[model],
                borderWidth: 1
            }));
            
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: patientsSorted,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: { beginAtZero: true, max: 1.0 }
                    }
                }
            });
        }
        
        // Generate Table
        function generateTable() {
            const tbody = document.getElementById('tableBody');
            const models = Object.keys(modelsData).sort();
            
            models.forEach(model => {
                patientsSorted.forEach(patient => {
                    if (!modelsData[model][patient]) return;
                    
                    const data = modelsData[model][patient];
                    const row = document.createElement('tr');
                    
                    row.innerHTML = `
                        <td><strong>${model}</strong></td>
                        <td>${patient}</td>
                        <td><span class="${getScoreClass(data.overall)}">${data.overall.toFixed(3)}</span></td>
                        <td>${data.language.toFixed(3)}</td>
                        <td>${data.engagement.toFixed(3)}</td>
                        <td>${data.fidelity.toFixed(3)}</td>
                        <td><span class="${getScoreClass(data.overall)}">${data.recommendation}</span></td>
                    `;
                    
                    tbody.appendChild(row);
                });
            });
        }
        
        // Initialize
        window.addEventListener('DOMContentLoaded', () => {
            generateSummaryCards();
            generateOverallChart();
            generateMetricsChart();
            generateRecommendationChart();
            generatePatientChart();
            generateTable();
        });
    </script>
</body>
</html>
"""

# Write HTML file
html_path = output_dir / "judge1_dashboard.html"
with open(html_path, 'w') as f:
    f.write(html_content)

print(f"✓ Saved: judge1_dashboard.html")
print(f"\nTo view the dashboard, open:")
print(f"  {html_path}")
