# Salesforce  
## Technology Service Delivery

# Service Disruption on Reporting Service  
## USA123 Instance  
### For Affected Customers  
### on September 12, 2025

# Root Cause Analysis

**Published on November 19, 2026**

We sincerely apologize for the impact this incident has caused for you and your business. At Salesforce, Trust is our #1 value, and security is our top priority. We value transparency and want to take this opportunity to outline the details regarding a recent service disruption that may have affected your ability to use Salesforce reporting services.

---

## Executive Summary — What Happened?

On September 12, 2025, between 14:08 and 15:42 Coordinated Universal Time (UTC), customers on the USA123 instance experienced failures when running scheduled reports after the Reporting Service became unavailable. The disruption followed an automated configuration update that introduced an invalid dependency reference within a Reporting Service component. Our preliminary assessment indicates that this invalid reference caused report execution to enter a failing retry loop, which exhausted available processing capacity and made scheduled report runs unsuccessful. We have no indication of customer data loss; data integrity verification remains in progress as part of the ongoing investigation. We restored service by rolling back the configuration change and restarting the affected Reporting Service components, and we are implementing additional pre-deployment validation and alerting controls to reduce the risk of recurrence while the root cause review continues.

---

## How did this issue impact Salesforce services?

During the disruption window, scheduled report executions on the USA123 instance failed because the Reporting Service was unavailable. Customers who depended on scheduled reporting during this period were unable to complete those runs as expected. Interactive use of other Salesforce services outside of Reporting was not the focus of this impact. Service was restored after the configuration rollback and component restart, and we continue to validate that customer data remained intact.

---

## Technical Details

### Detection and Initial Impact

On September 12, 2025, an automated configuration update was applied to the Reporting Service on the USA123 instance. Shortly afterward, customers began experiencing failures with scheduled report executions. The Technology team determined that the Reporting Service had become unavailable and initiated incident response to restore service and assess customer impact.

### Remediation

The Technology team rolled back the configuration change and restarted the affected Reporting Service components. Scheduled report execution capability was restored following these actions. Available evidence indicates that customer data was not lost; confirmation of data integrity remains part of the continuing review.

---

## Preliminary Root Cause Analysis

The Technology team’s preliminary investigation indicates that the incident was triggered by an automated configuration update to the Reporting Service that introduced an invalid dependency reference in one of the service’s components. When that reference could not be resolved at runtime, report execution work entered repeated retry behavior. Those retries consumed the service’s available processing capacity, which caused the Reporting Service to become unavailable and prevented scheduled reports from completing successfully on the USA123 instance.

We currently believe the invalid dependency reference was the primary technical factor behind the cascading failure in report execution handling. A related working theory is that a dependency validation control may have been left disabled after earlier testing and was therefore not in place to block the faulty configuration before deployment; this has not yet been confirmed. Because the investigation is still underway, this preliminary root cause may be revised as additional evidence is gathered.

Immediate recovery was achieved by reverting the configuration update and restarting the affected service components. As interim safeguards while the investigation continues, the Technology team has introduced automated pre-rollout dependency comparison checks and strengthened alerting on relevant threshold breaches to improve early detection and reduce the likelihood of a similar deployment-related disruption.

---

## Next Steps

To maintain the performance and reliability our customers expect from Salesforce and to prevent incidents like this from recurring, our focus is on continuous improvement. The Technology team has identified and is implementing the following actions:

- **Complete:**
  - Rolled back the faulty Reporting Service configuration on the USA123 instance and restarted the affected service components, restoring scheduled report execution.
  - Implemented interim pre-rollout dependency comparison checks and enhanced threshold-based notifications to improve detection of similar issues.

- **In Progress:**
  - Continuing the root cause investigation to confirm how the invalid dependency reference was introduced and whether dependency validation was inactive at the time of deployment.
  - Completing verification that customer data integrity was preserved throughout the incident.
  - Reviewing deployment and validation controls for configuration updates to Reporting Service components so unsafe changes are caught before rollout.
  - Evaluating monitoring and response practices so genuine service degradation is identified and acted on quickly.

We sincerely apologize for any impact this incident may have had on you and your business. Salesforce is fully committed to minimizing downtime when incidents do occur. We also continually assess and improve our tools, processes, and architecture to provide you with the best service possible.
