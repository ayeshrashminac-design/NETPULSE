
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.models.database import query_all, execute, log_action
from backend.routes.auth import role_required
from backend.services.monitoring import correlate_report

student_bp = Blueprint('student', __name__)


@student_bp.route('/student')
@role_required('student')
def student_dashboard():
    reports = query_all(
        '''SELECT * FROM student_reports
        WHERE user_id = %s
        ORDER BY created_at DESC''',
        (session['user_id'],),
    )

    return render_template(
        'student_dashboard.html',
        reports=reports
    )


@student_bp.route('/report', methods=['GET', 'POST'])
@role_required('student')
def report_issue():
    if request.method == 'POST':
        location = request.form.get('location', '').strip()
        category = request.form.get('category', '')
        description = request.form.get('description', '').strip()

        if not location or not category or not description:
            flash('Please complete all fields.', 'danger')

        else:
            rid = execute(
                '''INSERT INTO student_reports
                (user_id, location_label, category, description)
                VALUES (%s,%s,%s,%s)''',
                (
                    session['user_id'],
                    location,
                    category,
                    description,
                ),
            )

            matches = correlate_report(rid, location)

            log_action(
                'Submitted network issue report',
                f'Report #{rid}'
            )

            flash(
                f'Report submitted. {matches} related alert match(es) found.',
                'success'
            )

            return redirect(
                url_for('student.student_dashboard')
            )

    return render_template('report.html')
