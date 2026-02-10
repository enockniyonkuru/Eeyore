#!/usr/bin/env python3
"""
Generate an interactive HTML dashboard showing aggregated model rankings.
"""

import json
import pandas as pd
from pathlib import Path

# Load data
df = pd.read_csv('combined_evaluation_all_results.csv')

# Normalize and aggregate
j1_min, j1_max = df['judge1_overall'].min(), df['judge1_overall'].max()
j2_min, j2_max = df['judge2_overall'].min(), df['judge2_overall'].max()

df['judge1_normalized'] = (df['judge1_overall'] - j1_min) / (j1_max - j1_min)
df['judge2_normalized'] = (df['judge2_overall'] - j2_min) / (j2_max - j2_min)
df['aggregated_score'] = (df['judge1_normalized'] + df['judge2_normalized']) / 2

# Model stats
model_stats = df.groupby('model').agg({
    'aggregated_score': ['mean', 'std', 'min', 'max', 'count']
}).round(4)
model_stats.columns = ['Average', 'Std Dev', 'Min', 'Max', 'Count']
model_stats = model_stats.sort_values('Average', ascending=False)

# Prepare data
models = model_stats.index.tolist()
model_avgs = model_stats['Average'].tolist()

# Prepare per-patient data
patient_results = []
for model in ['Eeyore', 'GPT-5.2', 'Llama 3.1 70B']:
    model_data = df[df['model'] == model].sort_values('patient')
    for _, row in model_data.iterrows():
        patient_results.append({
            'model': model,
            'patient': row['patient'],
            'j1': round(row['judge1_overall'], 3),
            'j2': round(row['judge2_overall'], 3),
            'aggregated': round(row['aggregated_score'], 3),
            'j1_norm': round(row['judge1_normalized'], 3),
            'j2_norm': round(row['judge2_normalized'], 3)
        })

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Model Performance Rankings - Aggregated Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 25px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        
        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 32px;
        }
        
        .subtitle {
            color: #666;
            font-size: 16px;
            margin-bottom: 15px;
        }
        
        .ranking-badges {
            display: flex;
            gap: 20px;
            margin-top: 20px;
        }
        
        .badge {
            padding: 15px 25px;
            border-radius: 8px;
            font-weight: bold;
            text-align: center;
            flex: 1;
            color: white;
            font-size: 14px;
        }
        
        .badge.gold {
            background: linear-gradient(135deg, #FFD700, #FFA500);
            box-shadow: 0 4px 15px rgba(255, 215, 0, 0.3);
        }
        
        .badge.silver {
            background: linear-gradient(135deg, #C0C0C0, #808080);
            box-shadow: 0 4px 15px rgba(192, 192, 192, 0.3);
        }
        
        .badge.bronze {
            background: linear-gradient(135deg, #CD7F32, #8B4513);
            box-shadow: 0 4px 15px rgba(205, 127, 50, 0.3);
        }
        
        .badge-number {
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .badge-model {
            font-size: 18px;
            margin-bottom: 5px;
        }
        
        .badge-score {
            font-size: 16px;
            opacity: 0.95;
        }
        
        .charts-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 25px;
        }
        
        .chart-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        
        .chart-card h3 {
            color: #333;
            margin-bottom: 20px;
            font-size: 18px;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }
        
        .chart-card.full {
            grid-column: 1 / -1;
        }
        
        .insights {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 25px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        
        .insights h2 {
            color: #333;
            margin-bottom: 15px;
            font-size: 22px;
        }
        
        .insight-item {
            padding: 12px;
            margin: 10px 0;
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 4px;
            color: #555;
        }
        
        .insight-item strong {
            color: #333;
        }
        
        .recommendation {
            background: #e8f5e9;
            border-left-color: #4caf50;
            color: #2e7d32;
        }
        
        .warning {
            background: #fff3e0;
            border-left-color: #ff9800;
            color: #e65100;
        }
        
        .data-table {
            background: white;
            padding: 25px;
            border-radius: 10px;
            overflow-x: auto;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        
        .data-table h2 {
            color: #333;
            margin-bottom: 15px;
            font-size: 22px;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
        }
        
        th {
            background: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }
        
        td {
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }
        
        tr:nth-child(even) {
            background: #f5f5f5;
        }
        
        tr:hover {
            background: #efefef;
        }
        
        .score-high {
            background: #c8e6c9;
            font-weight: bold;
            color: #1b5e20;
        }
        
        .score-medium {
            background: #fff9c4;
            font-weight: bold;
            color: #f57f17;
        }
        
        .score-low {
            background: #ffcccc;
            font-weight: bold;
            color: #b71c1c;
        }
        
        .model-eeyore { color: #e74c3c; font-weight: bold; }
        .model-gpt { color: #27ae60; font-weight: bold; }
        .model-llama { color: #3498db; font-weight: bold; }
        
        @media (max-width: 1024px) {
            .charts-container {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🏆 Model Performance Rankings</h1>
            <p class="subtitle">Aggregated Quality Assessment: Judge1 (Fidelity) + Judge2 (Realism)</p>
            
            <div class="ranking-badges">
                <div class="badge gold">
                    <div class="badge-number">🥇</div>
                    <div class="badge-model">1st Place</div>
                    <div class="badge-model" style="font-size: 20px;">GPT-5.2</div>
                    <div class="badge-score">Score: 0.564</div>
                </div>
                <div class="badge silver">
                    <div class="badge-number">🥈</div>
                    <div class="badge-model">2nd Place</div>
                    <div class="badge-model" style="font-size: 20px;">Llama 3.1 70B</div>
                    <div class="badge-score">Score: 0.411</div>
                </div>
                <div class="badge bronze">
                    <div class="badge-number">🥉</div>
                    <div class="badge-model">3rd Place</div>
                    <div class="badge-model" style="font-size: 20px;">Eeyore</div>
                    <div class="badge-score">Score: 0.237</div>
                </div>
            </div>
        </header>
        
        <div class="insights">
            <h2>📊 Key Findings</h2>
            <div class="insight-item recommendation">
                <strong>✓ WINNER: GPT-5.2</strong> - Highest aggregated score (0.564) with strongest overall performance. Excels in both fidelity and realism, particularly for Patient_1 (0.995 aggregated).
            </div>
            <div class="insight-item recommendation">
                <strong>✓ RUNNER-UP: Llama 3.1 70B</strong> - Moderate performance (0.411 avg) with variable results. Strong on specific patients (Patient_6: 0.787) but weak on others.
            </div>
            <div class="insight-item warning">
                <strong>⚠ NEEDS IMPROVEMENT: Eeyore</strong> - Lowest aggregated score (0.237 avg) indicating significant gaps in both fidelity and realism. Only 10% of evaluations rated as "Acceptable" or higher.
            </div>
            <div class="insight-item">
                <strong>💡 Methodology:</strong> Aggregated score = Average of normalized Judge1 and Judge2 scores (0-1 scale), combining profile fidelity with conversational realism.
            </div>
        </div>
        
        <div class="charts-container">
            <div class="chart-card">
                <h3>📈 Overall Model Rankings</h3>
                <canvas id="rankingChart"></canvas>
            </div>
            <div class="chart-card">
                <h3>📊 Average Scores by Model</h3>
                <canvas id="statsChart"></canvas>
            </div>
            <div class="chart-card full">
                <h3>👥 Per-Patient Performance Comparison</h3>
                <canvas id="patientChart"></canvas>
            </div>
        </div>
        
        <div class="data-table">
            <h2>📋 Detailed Results Table</h2>
            <table>
                <thead>
                    <tr>
                        <th>Model</th>
                        <th>Patient</th>
                        <th>Judge1 Score</th>
                        <th>Judge2 Score</th>
                        <th>Aggregated</th>
                        <th>Rating</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                </tbody>
            </table>
        </div>
    </div>

    <script>
        // Data
        const patientResults = """ + json.dumps(patient_results) + """;
        
        // Ranking Chart
        const modelNames = ['GPT-5.2', 'Llama 3.1 70B', 'Eeyore'];
        const modelScores = [0.564, 0.411, 0.237];
        const modelColors = ['#27ae60', '#3498db', '#e74c3c'];
        
        new Chart(document.getElementById('rankingChart'), {
            type: 'bar',
            data: {
                labels: modelNames,
                datasets: [{
                    label: 'Aggregated Score',
                    data: modelScores,
                    backgroundColor: modelColors,
                    borderColor: '#333',
                    borderWidth: 2,
                    borderRadius: 8
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { color: '#333', font: { weight: 'bold' } },
                        grid: { color: '#eee' }
                    },
                    y: {
                        ticks: { color: '#333', font: { weight: 'bold' } }
                    }
                }
            }
        });
        
        // Stats Chart (min, avg, max)
        new Chart(document.getElementById('statsChart'), {
            type: 'line',
            data: {
                labels: modelNames,
                datasets: [
                    {
                        label: 'Min Score',
                        data: [0.478, 0.228, 0.0],
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.1)',
                        borderWidth: 2,
                        fill: true
                    },
                    {
                        label: 'Avg Score',
                        data: [0.564, 0.411, 0.237],
                        borderColor: '#f39c12',
                        backgroundColor: 'rgba(243, 156, 18, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        pointRadius: 6,
                        pointHoverRadius: 8
                    },
                    {
                        label: 'Max Score',
                        data: [0.995, 0.787, 0.753],
                        borderColor: '#27ae60',
                        backgroundColor: 'rgba(39, 174, 96, 0.1)',
                        borderWidth: 2,
                        fill: true
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { font: { size: 12 }, usePointStyle: true } }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { color: '#333' },
                        grid: { color: '#eee' }
                    },
                    x: {
                        ticks: { color: '#333' },
                        grid: { color: '#eee' }
                    }
                }
            }
        });
        
        // Per-Patient Comparison
        const patients = ['Patient_1', 'Patient_2', 'Patient_3', 'Patient_4', 'Patient_5',
                         'Patient_6', 'Patient_7', 'Patient_8', 'Patient_9', 'Patient_10'];
        
        const eeyoreScores = patientResults
            .filter(r => r.model === 'Eeyore')
            .map(r => r.aggregated);
        const gptScores = patientResults
            .filter(r => r.model === 'GPT-5.2')
            .map(r => r.aggregated);
        const llamaScores = patientResults
            .filter(r => r.model === 'Llama 3.1 70B')
            .map(r => r.aggregated);
        
        new Chart(document.getElementById('patientChart'), {
            type: 'line',
            data: {
                labels: patients,
                datasets: [
                    {
                        label: 'GPT-5.2',
                        data: gptScores,
                        borderColor: '#27ae60',
                        backgroundColor: 'rgba(39, 174, 96, 0.05)',
                        borderWidth: 3,
                        tension: 0.4,
                        pointRadius: 5,
                        pointBackgroundColor: '#27ae60'
                    },
                    {
                        label: 'Llama 3.1 70B',
                        data: llamaScores,
                        borderColor: '#3498db',
                        backgroundColor: 'rgba(52, 152, 219, 0.05)',
                        borderWidth: 3,
                        tension: 0.4,
                        pointRadius: 5,
                        pointBackgroundColor: '#3498db'
                    },
                    {
                        label: 'Eeyore',
                        data: eeyoreScores,
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.05)',
                        borderWidth: 3,
                        tension: 0.4,
                        pointRadius: 5,
                        pointBackgroundColor: '#e74c3c'
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { font: { size: 12 }, usePointStyle: true } }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { color: '#333', callback: function(v) { return v.toFixed(2); } },
                        grid: { color: '#eee' }
                    },
                    x: {
                        ticks: { color: '#333' },
                        grid: { color: '#eee' }
                    }
                }
            }
        });
        
        // Populate Table
        const tbody = document.getElementById('tableBody');
        patientResults.forEach(result => {
            const row = document.createElement('tr');
            
            let modelClass = '';
            if (result.model === 'Eeyore') modelClass = 'model-eeyore';
            else if (result.model === 'GPT-5.2') modelClass = 'model-gpt';
            else modelClass = 'model-llama';
            
            let scoreClass = '';
            if (result.aggregated >= 0.7) scoreClass = 'score-high';
            else if (result.aggregated >= 0.4) scoreClass = 'score-medium';
            else scoreClass = 'score-low';
            
            const rating = result.aggregated >= 0.7 ? 'Excellent' : 
                          result.aggregated >= 0.55 ? 'Good' : 
                          result.aggregated >= 0.4 ? 'Acceptable' : 'Poor';
            
            row.innerHTML = `
                <td class="${modelClass}">${result.model}</td>
                <td>${result.patient}</td>
                <td>${result.j1.toFixed(3)}</td>
                <td>${result.j2.toFixed(3)}</td>
                <td class="${scoreClass}">${result.aggregated.toFixed(3)}</td>
                <td>${rating}</td>
            `;
            tbody.appendChild(row);
        });
    </script>
</body>
</html>"""

with open('visualizations/aggregated_model_rankings_dashboard.html', 'w') as f:
    f.write(html_content)

print("✅ Created: aggregated_model_rankings_dashboard.html")
print(f"📊 Dashboard ready for viewing!")
