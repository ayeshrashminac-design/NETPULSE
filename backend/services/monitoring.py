
from backend.config import LIMITS
from backend.models.database import query_all, query_one, execute


def detect_anomalies(measurement_id, values):
    """Use a historical statistical baseline when enough prior samples exist."""
    alerts = []

    labels = {
        'latency_ms': 'High latency',
        'jitter_ms': 'High jitter',
        'packet_loss': 'Packet loss',
        'dns_ms': 'Slow DNS response',
    }

    current = query_one(
        'SELECT location_label FROM network_measurements WHERE measurement_id=%s',
        (measurement_id,),
    )

    location = current['location_label'] if current else ''

    for metric, fallback_limit in LIMITS.items():
        value = float(values[metric])

        sql = (
            'SELECT ' + metric + ' AS metric_value FROM network_measurements '
            'WHERE LOWER(location_label)=LOWER(%s) AND measurement_id < %s '
            'ORDER BY measured_at DESC LIMIT 30'
        )

        history = query_all(sql, (location, measurement_id))

        if len(history) >= 5:
            samples = [float(row['metric_value']) for row in history]
            mean = sum(samples) / len(samples)
            variance = sum((x - mean) ** 2 for x in samples) / len(samples)
            std = variance ** 0.5

            upper = mean + 2 * std
            is_anomaly = value > upper if std > 0 else value > mean
            high = value > mean + 3 * std if std > 0 else value > mean

            method = (
                f'historical baseline (n={len(samples)}, '
                f'mean={mean:.2f}, SD={std:.2f}, upper bound={upper:.2f})'
            )
        else:
            upper = fallback_limit
            is_anomaly = value > upper
            high = value > upper * 2

            method = (
                f'fallback demonstration threshold ({upper:.2f}); '
                'fewer than 5 historical samples'
            )

        if is_anomaly:
            severity = 'High' if high else 'Medium'

            alerts.append((
                labels[metric],
                severity,
                f'{metric.replace("_", " ")} measured {value:.2f}; {method}.'
            ))

    if int(values['availability']) == 0:
        alerts.append((
            'Connectivity unavailable',
            'High',
            'The measurement indicates that connectivity was unavailable.'
        ))

    for kind, severity, description in alerts:
        execute(
            '''INSERT INTO anomaly_alerts
            (measurement_id, anomaly_type, severity, description)
            VALUES (%s,%s,%s,%s)''',
            (measurement_id, kind, severity, description),
        )

    return len(alerts)


def correlate_report(report_id, location):
    # Match reports and alerts at the same location within 24 hours.
    alerts = query_all(
        '''SELECT a.alert_id, m.location_label, a.anomaly_type, a.detected_at
        FROM anomaly_alerts a
        JOIN network_measurements m
            ON m.measurement_id = a.measurement_id
        JOIN student_reports r
            ON r.report_id = %s
        WHERE LOWER(m.location_label) = LOWER(r.location_label)
        AND ABS(EXTRACT(EPOCH FROM (r.created_at - a.detected_at))) <= 86400''',
        (report_id,),
    )

    count = 0

    for alert in alerts:
        reason = (
            f"Same location ({location}) and within 24 hours; "
            f"related metric: {alert['anomaly_type']}."
        )

        try:
            result = execute(
                '''INSERT INTO report_correlations
                (report_id, alert_id, matching_reason)
                VALUES (%s,%s,%s)
                ON CONFLICT (report_id, alert_id) DO NOTHING''',
                (report_id, alert['alert_id'], reason),
            )

            if result is not None:
                count += 1

        except Exception:
            pass

    return count


def correlate_existing_reports(measurement_id, location):
    # Also handle measurements added after a student report.
    matches = query_all(
        '''SELECT r.report_id, a.alert_id, a.anomaly_type
        FROM student_reports r
        JOIN anomaly_alerts a
            ON a.measurement_id = %s
        WHERE LOWER(r.location_label) = LOWER(%s)
        AND ABS(EXTRACT(EPOCH FROM (r.created_at - a.detected_at))) <= 86400''',
        (measurement_id, location),
    )

    count = 0

    for match in matches:
        reason = (
            f"Same location ({location}) and within 24 hours; "
            f"related metric: {match['anomaly_type']}."
        )

        result = execute(
            '''INSERT INTO report_correlations
            (report_id, alert_id, matching_reason)
            VALUES (%s,%s,%s)
            ON CONFLICT (report_id, alert_id) DO NOTHING''',
            (match['report_id'], match['alert_id'], reason),
        )

        if result is not None:
            count += 1

    return count
