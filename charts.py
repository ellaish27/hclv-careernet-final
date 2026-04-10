import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server-side rendering
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
from models import AcademicRecord

GRADE_POINTS = {'A': 6, 'B': 5, 'C': 4, 'D': 3, 'E': 2, 'O': 1, 'F': 0, 'N/A': 0}
EXAM_TYPES = ['BOT', 'MT', 'EOT']
SUBJECT_COLORS = {
    'Physics': '#8b5cf6', 'Mathematics': '#10b981', 'Math': '#10b981',
    'Chemistry': '#ef4444', 'Biology': '#22c55e', 'History': '#6366f1',
    'Geography': '#14b8a6', 'Economics': '#f97316', 'General Paper': '#ec4899',
    'GP': '#ec4899', 'TD': '#f59e0b', 'Sub ICT': '#0ea5e9', 'Subsidiary ICT': '#0ea5e9',
    'Technical Drawing': '#f59e0b', 'Subsidiary Mathematics': '#64748b'
}
DEFAULT_COLOR = '#64748b'

def generate_performance_chart(student_id, term):
    """Generates a line chart: X=Exam Type, Y=Grade Points, Lines=Subjects"""
    records = AcademicRecord.query.filter_by(student_id=student_id, term=term, paper_code='FINAL').all()
    if not records:
        return _placeholder("No records for this term"), {}

    # Organize: {subject: {exam_type: points}}
    subject_data = {}
    for rec in records:
        if rec.exam_type in EXAM_TYPES:
            pts = GRADE_POINTS.get(rec.grade.upper() if rec.grade else 'N/A', 0)
            subject_data.setdefault(rec.subject, {e: None for e in EXAM_TYPES})
            subject_data[rec.subject][rec.exam_type] = pts

    subjects = sorted(subject_data.keys())
    x = np.arange(len(EXAM_TYPES))
    fig, ax = plt.subplots(figsize=(9, max(4.5, len(subjects)*0.4)), dpi=120)

    for sub in subjects:
        points = [subject_data[sub][e] if subject_data[sub][e] is not None else 0 for e in EXAM_TYPES]
        color = SUBJECT_COLORS.get(sub, DEFAULT_COLOR)
        ax.plot(x, points, marker='o', linewidth=2.5, label=sub, color=color, markersize=6)
        
        for i, p in enumerate(points):
            if p > 0:
                grade_label = {v: k for k, v in GRADE_POINTS.items()}.get(p, '')
                ax.text(i, p + 0.2, grade_label, ha='center', va='bottom', fontsize=8, fontweight='bold', color=color)

    ax.set_xticks(x)
    ax.set_xticklabels(EXAM_TYPES, fontsize=10)
    ax.set_ylabel('Grade Points (A=6 → F=0)', fontsize=10)
    ax.set_title(f'Performance Trends: {term}', fontsize=14, fontweight='bold', pad=15)
    ax.set_ylim(-0.5, 6.5)
    ax.yaxis.grid(True, linestyle='--', alpha=0.4)
    ax.legend(loc='upper left', bbox_to_anchor=(1, 1), fontsize=9)
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode('utf8'), {}

def _placeholder(msg):
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.text(0.5, 0.5, msg, ha='center', va='center', fontsize=12, color='gray', style='italic')
    ax.axis('off')
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode('utf8')