
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, Response
from backend.config import LIMITS
from backend.models.database import query_all, query_one, execute, log_action
from backend.routes.auth import role_required
from backend.services.monitoring import detect_anomalies, correlate_existing_reports

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/admin')
@role_required('admin')
def admin_dashboard():
    stats = {
        'measurements': query_one(
            'SELECT COUNT(*) AS n FROM network_measurements'
        )['n'],

        'alerts': query_one(
            'SELECT COUNT(*) AS n FROM anomaly_alerts'
        )['n'],

        'reports': query_one(
            "SELECT COUNT(*) AS n FROM student_reports WHERE status != 'Resolved'"
        )['n'],

        'correlations': query_one(
            'SELECT COUNT(*) AS n FROM report_correlations'
        )['n'],
    }

    measurements = query_all(
        'SELECT * FROM network_measurements '
        'ORDER BY measured_at DESC LIMIT 8'
    )

    alerts = query_all(
        'SELECT a.*, m.location_label FROM anomaly_alerts a '
        'JOIN network_measurements m '
        'ON m.measurement_id = a.measurement_id '
        'ORDER BY a.detected_at DESC LIMIT 8'
    )

    return render_template(
        'admin_dashboard.html',
        stats=stats,
        measurements=measurements,
        alerts=alerts
    )


@admin_bp.route('/measurement', methods=['GET', 'POST'])
@role_required('admin')
def measurement():
    if request.method == 'POST':
        try:
            loc = request.form['location'].strip()

            vals = {
                k: float(request.form[k])
                for k in [
                    'latency_ms',
                    'jitter_ms',
                    'packet_loss',
                    'dns_ms'
                ]
            }

            vals['availability'] = (
                request.form.get('availability', '1') == '1'
            )

            if (
                not loc
                or min(
                    vals['latency_ms'],
                    vals['jitter_ms'],
                    vals['packet_loss'],
                    vals['dns_ms']
                ) < 0
                or vals['packet_loss'] > 100
            ):
                raise ValueError()

            mid = execute(
                '''INSERT INTO network_measurements
                (location_label, latency_ms, jitter_ms, packet_loss,
                 dns_ms, availability, source_label, created_by)
                VALUES (%s,%s,%s,%s,%s,%s,'SIMULATED',%s)''',

                (
                    loc,
                    vals['latency_ms'],
                    vals['jitter_ms'],
                    vals['packet_loss'],
                    vals['dns_ms'],
                    vals['availability'],
                    session['user_id'],
                ),
            )

            n = detect_anomalies(mid, vals)

            correlate_existing_reports(mid, loc)

            log_action(
                'Added simulated measurement',
                f'Measurement #{mid}'
            )

            flash(
                f'Simulated measurement saved. {n} anomaly alert(s) generated.',
                'success'
            )

            return redirect(url_for('admin.measurements'))

        except (ValueError, KeyError):
            flash(
                'Enter valid non-negative metric values. '
                'Packet loss must be between 0 and 100.',
                'danger'
            )

    return render_template('measurement.html', limits=LIMITS)


@admin_bp.route('/measurements')
@role_required('admin')
def measurements():
    rows = query_all(
        'SELECT * FROM network_measurements '
        'ORDER BY measured_at DESC'
    )

    return render_template('measurements.html', rows=rows)


@admin_bp.route('/alerts')
@role_required('admin')
def alerts():
    rows = query_all(
        'SELECT a.*, m.location_label, m.latency_ms, '
        'm.jitter_ms, m.packet_loss, m.dns_ms '
        'FROM anomaly_alerts a '
        'JOIN network_measurements m '
        'ON m.measurement_id = a.measurement_id '
        'ORDER BY a.detected_at DESC'
    )

    return render_template('alerts.html', rows=rows)


@admin_bp.route('/reports')
@role_required('admin')
def reports():
    rows = query_all(
        'SELECT r.*, u.full_name FROM student_reports r '
        'JOIN users u ON u.user_id = r.user_id '
        'ORDER BY r.created_at DESC'
    )

    return render_template('reports.html', rows=rows)


@admin_bp.route('/report/<int:report_id>/status', methods=['POST'])
@role_required('admin')
def update_report(report_id):
    status = request.form.get('status')

    if status in ['Pending', 'Investigating', 'Resolved']:
        execute(
            'UPDATE student_reports SET status=%s WHERE report_id=%s',
            (status, report_id)
        )

        log_action(
            'Updated report status',
            f'Report #{report_id}: {status}'
        )

        flash('Report status updated.', 'success')

    return redirect(url_for('admin.reports'))


@admin_bp.route('/correlations')
@role_required('admin')
def correlations():
    rows = query_all(
        '''SELECT c.*, r.location_label, r.category, r.description,
        a.anomaly_type, a.severity, a.detected_at
        FROM report_correlations c
        JOIN student_reports r ON r.report_id = c.report_id
        JOIN anomaly_alerts a ON a.alert_id = c.alert_id
        ORDER BY c.created_at DESC'''
    )

    return render_template('correlations.html', rows=rows)


@admin_bp.route('/export/measurements.csv')
@role_required('admin')
def export_measurements():
    rows = query_all(
        '''SELECT measurement_id, location_label, latency_ms,
        jitter_ms, packet_loss, dns_ms, availability,
        source_label, measured_at
        FROM network_measurements
        ORDER BY measured_at DESC'''
    )

    lines = [
        'measurement_id,location,latency_ms,jitter_ms,packet_loss,'
        'dns_ms,availability,source,measured_at'
    ]

    for r in rows:
        lines.append(
            ','.join(
                '"' + str(r[k]).replace('"', '""') + '"'
                for k in [
                    'measurement_id',
                    'location_label',
                    'latency_ms',
                    'jitter_ms',
                    'packet_loss',
                    'dns_ms',
                    'availability',
                    'source_label',
                    'measured_at',
                ]
            )
        )

    return Response(
        '\n'.join(lines),
        mimetype='text/csv',
        headers={
            'Content-Disposition':
            'attachment; filename=netpulse_measurements.csv'
        },
    )
