#!/usr/bin/env python3
"""
Combined Judge HTML Dashboard
Interactive dashboard comparing Judge1 (Fidelity) and Judge2 (Realism)
"""

import json
import csv
from pathlib import Path

results_dir = Path(__file__).parent / "combined_evaluation"
viz_dir = results_dir / "visualizations"
viz_dir.mkdir(exist_ok=True)

# Read combined data
with open(results_dir / "combined_evaluation_all_results.csv", 'r') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# Create HTML
html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Combined Judge Evaluation - Eeyore Assessment</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1600px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 30px;
        }
        
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 32px;
        }
        
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 16px;
            border-bottom: 3px solid #667eea;
            padding-bottom: 15px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        
        .stat-card h3 {
            font-size: 12px;
            opacity: 0.9;
            margin-bottom: 8px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .stat-card .value {
            font-size: 28px;
            font-weight: bold;
        }
        
        .judge-section {
            margin-bottom: 40px;
        }
        
        .judge-section h2 {
            color: #333;
            font-size: 24px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        
        .judge1-section h2 {
            border-bottom-color: #667eea;
        }
        
        .judge2-section h2 {
            border-bottom-color: #f093fb;
        }
        
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 30px;
            margin-bottom: 30px;
        }
        
        .chart-container {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .chart-container h3 {
            color: #333;
            margin-bottom: 15px;
            font-size: 16px;
            font-weight: 600;
        }
        
        .chart-canvas {
            max-height: 350px;
        }
        
        .table-container {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin-top: 30px;
            overflow-x: auto;
        }
        
        .table-container h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 20px;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        
        thead {
            background: #667eea;
            color: white;
            position: sticky;
            top: 0;
        }
        
        th {
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }
        
        td {
            padding: 10px 12px;
            border-bottom: 1px solid #ddd;
        }
        
        tbody tr:hover {
            background: #f0f0f0;
        }
        
        .score-cell {
            font-weight: 600;
        }
        
        .score-high {
            color: #388e3c;
        }
        
        .score-medium {
            color: #f57c00;
        }
        
        .score-low {
            color: #d32f2f;
        }
        
        .agreement-high {
            background: #c8e6c9;
            color: #1b5e20;
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: 500;
        }
        
        .agreement-medium {
            background: #ffe0b2;
            color: #e65100;
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: 500;
        }
        
        .agreement-low {
            background: #ffebee;
            color: #c62828;
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: 500;
        }
        
        .insights {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 20px;
            border-radius: 4px;
            margin-bottom: 30px;
        }
        
        .insights h3 {
            color: #1565c0;
            margin-bottom: 10px;
        }
        
        .insights ul {
            margin-left: 20px;
            color: #424242;
            line-height: 1.8;
        }
        
        .insights li {
            margin-bottom: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔬 Combined Judge Evaluation Dashboard</h1>
        <div class="subtitle">Comparing Judge1 (Profile Fidelity) & Judge2 (Conversational Realism)</div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Evaluations</h3>
                <div class="value">30</div>
            </div>
            <div class="stat-card">
                <h3>Models Tested</h3>
                <div class="value">3</div>
            </div>
            <div class="stat-card">
                <h3>Patients</h3>
                <div class="value">10</div>
            </div>
            <div class="stat-card">
                <h3>Judge Agreement</h3>
                <div class="value">6.7%</div>
            </div>
        </div>
        
        <!-- KEY INSIGHTS -->
        <div class="insights">
            <h3>📌 Key Findings</h3>
            <ul>
                <li><strong>Judge Disagreement:</strong> 93.3% of evaluations show LOW agreement between judges (score difference > 0.30), indicating that Fidelity and Realism measure different aspects of quality</li>
                <li><strong>GPT-5.2 Paradox:</strong> Highest fidelity (0.874) but average realism (0.358) - excellent profile matching but inconsistent conversation quality</li>
                <li><strong>Llama 3.1 Strength:</strong> Second-best fidelity (0.809) with balanced realism score</li>
                <li><strong>Eeyore Challenge:</strong> Lower fidelity (0.658) with lowest realism (0.334) - both dimensions need improvement</li>
            </ul>
        </div>
        
        <!-- JUDGE1 SECTION -->
        <div class="judge-section judge1-section">
            <h2>👤 Judge1: Profile Fidelity Assessment</h2>
            <p style="color: #666; margin-bottom: 20px;">
                Evaluates how well the simulated patient adheres to the clinical profile characteristics
            </p>
            <div class="charts-grid">
                <div class="chart-container">
                    <h3>Average Fidelity Scores by Model</h3>
                    <canvas id="judge1Chart" class="chart-canvas"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Judge1 Component Metrics</h3>
                    <canvas id="judge1ComponentChart" class="chart-canvas"></canvas>
                </div>
            </div>
        </div>
        
        <!-- JUDGE2 SECTION -->
        <div class="judge-section judge2-section">
            <h2>💬 Judge2: Conversational Realism Assessment</h2>
            <p style="color: #666; margin-bottom: 20px;">
                Evaluates how realistically the patient communicates within the conversation
            </p>
            <div class="charts-grid">
                <div class="chart-container">
                    <h3>Average Realism Scores by Model</h3>
                    <canvas id="judge2Chart" class="chart-canvas"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Judge2 Component Metrics</h3>
                    <canvas id="judge2ComponentChart" class="chart-canvas"></canvas>
                </div>
            </div>
        </div>
        
        <!-- COMPARISON SECTION -->
        <div class="judge-section">
            <h2>⚖️ Judge Comparison</h2>
            <div class="charts-grid">
                <div class="chart-container">
                    <h3>Judge1 vs Judge2 Correlation</h3>
                    <canvas id="correlationChart" class="chart-canvas"></canvas>
                </div>
                <div class="chart-container">
                    <h3>Score Difference by Model</h3>
                    <canvas id="differenceChart" class="chart-canvas"></canvas>
                </div>
            </div>
        </div>
        
        <!-- DETAILED RESULTS TABLE -->
        <div class="table-container">
            <h2>📊 Detailed Results by Model and Patient</h2>
            <table>
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Patient</th>
                        <th style="background: #667eea;">J1 Overall</th>
                        <th style="background: #667eea;">J1 Fidelity</th>
                        <th style="background: #f093fb;">J2 Overall</th>
                        <th style="background: #f093fb;">J2 Realism</th>
                        <th>Difference</th>
                        <th>Agreement</th>
                    </tr>
                </thead>
                <tbody id="resultsTable">
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        // Build table rows from data
'''

# Add table rows as plain JavaScript
for row in rows:
    model = row["model"]
    patient = row["patient"]
    j1_overall = float(row["judge1_overall"])
    j1_fidelity = float(row["judge1_fidelity"])
    j2_overall = float(row["judge2_overall"])
    j2_realism = float(row["judge2_realism"])
    diff = float(row["score_difference"])
    agreement = row["judge_agreement"]
    
    # Determine score class
    j1_class = 'score-high' if j1_overall > 0.7 else 'score-medium' if j1_overall > 0.5 else 'score-low'
    j2_class = 'score-high' if j2_overall > 0.7 else 'score-medium' if j2_overall > 0.5 else 'score-low'
    
    # Determine agreement class
    agr_class = f'agreement-{agreement.lower()}'
    
    # Build row
    diff_sign = '+' if diff > 0 else ''
    
    html_content += f"""        
        (function() {{
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>{model}</td>
                <td>{patient}</td>
                <td class="score-cell {j1_class}">{j1_overall:.3f}</td>
                <td>{j1_fidelity:.3f}</td>
                <td class="score-cell {j2_class}">{j2_overall:.3f}</td>
                <td>{j2_realism:.3f}</td>
                <td>{diff_sign}{diff:.3f}</td>
                <td><span class="{agr_class}">{agreement}</span></td>
            `;
            document.getElementById('resultsTable').appendChild(tr);
        }})();
"""

html_content += '''
        
        // Prepare aggregated data for charts
        const aggregateData = () => {
            const models = {};
            
            // Initialize model data
            ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B'].forEach(m => {
                models[m] = {
                    judge1_overall: [],
                    judge1_fidelity: [],
                    judge2_overall: [],
                    judge2_realism: []
                };
            });
            
            // Parse all rows and aggregate by model
            document.querySelectorAll('#resultsTable tr').forEach(row => {
                const cells = row.querySelectorAll('td');
                if (cells.length > 0) {
                    const model = cells[0].textContent;
                    if (models[model]) {
                        models[model].judge1_overall.push(parseFloat(cells[2].textContent));
                        models[model].judge1_fidelity.push(parseFloat(cells[3].textContent));
                        models[model].judge2_overall.push(parseFloat(cells[4].textContent));
                        models[model].judge2_realism.push(parseFloat(cells[5].textContent));
                    }
                }
            });
            
            // Calculate averages
            const averages = {};
            Object.keys(models).forEach(model => {
                averages[model] = {
                    judge1_overall: models[model].judge1_overall.reduce((a,b) => a+b, 0) / models[model].judge1_overall.length,
                    judge1_fidelity: models[model].judge1_fidelity.reduce((a,b) => a+b, 0) / models[model].judge1_fidelity.length,
                    judge2_overall: models[model].judge2_overall.reduce((a,b) => a+b, 0) / models[model].judge2_overall.length,
                    judge2_realism: models[model].judge2_realism.reduce((a,b) => a+b, 0) / models[model].judge2_realism.length
                };
            });
            
            return averages;
        };
        
        const data = aggregateData();
        const modelList = Object.keys(data).sort();
        
        // Chart 1: Judge1 Overall
        const judge1Ctx = document.getElementById('judge1Chart').getContext('2d');
        new Chart(judge1Ctx, {
            type: 'bar',
            data: {
                labels: modelList,
                datasets: [{
                    label: 'Fidelity Score',
                    data: modelList.map(m => data[m].judge1_overall),
                    backgroundColor: ['#667eea', '#764ba2', '#f093fb']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: { legend: { display: false } },
                scales: { y: { min: 0, max: 1 } }
            }
        });
        
        // Chart 2: Judge1 Components
        const judge1CompCtx = document.getElementById('judge1ComponentChart').getContext('2d');
        new Chart(judge1CompCtx, {
            type: 'radar',
            data: {
                labels: ['Overall', 'Fidelity'],
                datasets: modelList.map((model, idx) => ({
                    label: model,
                    data: [data[model].judge1_overall, data[model].judge1_fidelity],
                    borderColor: ['#667eea', '#764ba2', '#f093fb'][idx],
                    backgroundColor: ['#667eea33', '#764ba233', '#f093fb33'][idx]
                }))
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                scales: { r: { min: 0, max: 1 } }
            }
        });
        
        // Chart 3: Judge2 Overall
        const judge2Ctx = document.getElementById('judge2Chart').getContext('2d');
        new Chart(judge2Ctx, {
            type: 'bar',
            data: {
                labels: modelList,
                datasets: [{
                    label: 'Realism Score',
                    data: modelList.map(m => data[m].judge2_overall),
                    backgroundColor: ['#667eea', '#764ba2', '#f093fb']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: { legend: { display: false } },
                scales: { y: { min: 0, max: 1 } }
            }
        });
        
        // Chart 4: Judge2 Components
        const judge2CompCtx = document.getElementById('judge2ComponentChart').getContext('2d');
        new Chart(judge2CompCtx, {
            type: 'radar',
            data: {
                labels: ['Overall', 'Realism'],
                datasets: modelList.map((model, idx) => ({
                    label: model,
                    data: [data[model].judge2_overall, data[model].judge2_realism],
                    borderColor: ['#667eea', '#764ba2', '#f093fb'][idx],
                    backgroundColor: ['#667eea33', '#764ba233', '#f093fb33'][idx]
                }))
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                scales: { r: { min: 0, max: 1 } }
            }
        });
        
        // Chart 5: Correlation
        const corrCtx = document.getElementById('correlationChart').getContext('2d');
        new Chart(corrCtx, {
            type: 'scatter',
            data: {
                datasets: modelList.map((model, idx) => ({
                    label: model,
                    data: [{x: data[model].judge1_overall, y: data[model].judge2_overall}],
                    backgroundColor: ['#667eea', '#764ba2', '#f093fb'][idx],
                    borderColor: ['#667eea', '#764ba2', '#f093fb'][idx],
                    pointRadius: 8
                }))
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                scales: { x: { min: 0.5, max: 1 }, y: { min: 0.25, max: 0.4 } },
                plugins: { filler: { propagate: true } }
            }
        });
        
        // Chart 6: Difference
        const diffCtx = document.getElementById('differenceChart').getContext('2d');
        const differences = modelList.map(m => data[m].judge1_overall - data[m].judge2_overall);
        new Chart(diffCtx, {
            type: 'bar',
            data: {
                labels: modelList,
                datasets: [{
                    label: 'Judge1 - Judge2',
                    data: differences,
                    backgroundColor: differences.map(d => d > 0 ? '#4caf50' : '#f44336')
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: { legend: { display: false } },
                scales: { y: { min: -0.6, max: 0.1 } }
            }
        });
    </script>
</body>
</html>
'''

# Write HTML file
output_path = results_dir / "visualizations" / "combined_dashboard.html"
with open(output_path, 'w') as f:
    f.write(html_content)

print(f"✓ Generated combined_dashboard.html: {output_path}")
