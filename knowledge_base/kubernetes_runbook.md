# Kubernetes Troubleshooting Guide

## Pod CrashLoopBackOff

### Problem Description
A Kubernetes pod is stuck in CrashLoopBackOff state, continuously restarting and failing.

### Symptoms
- Pod status shows "CrashLoopBackOff"
- Pod restart count increasing
- Application not accessible
- Events showing container exit codes

### Diagnosis Steps
1. Check pod status:
   ```bash
   kubectl get pods -n namespace
   kubectl describe pod pod-name -n namespace
   ```

2. View pod logs:
   ```bash
   kubectl logs pod-name -n namespace
   kubectl logs pod-name -n namespace --previous
   ```

3. Check events:
   ```bash
   kubectl get events -n namespace --sort-by='.lastTimestamp'
   ```

### Common Root Causes

#### 1. Application Errors
- Application crashes on startup
- Missing environment variables
- Configuration errors
- Code bugs

**Solution:**
- Review application logs
- Check environment variable configuration
- Verify ConfigMaps and Secrets are present
- Fix application code if needed

#### 2. Resource Limits (OOMKilled)
- Memory limit too low
- CPU limit too restrictive
- Container killed by Kubernetes

**Solution:**
```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "100m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

#### 3. Failed Health Checks
- Liveness probe failing
- Readiness probe failing
- Probe timeout too aggressive

**Solution:**
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
  timeoutSeconds: 5
readinessProbe:
  httpGet:
    path: /ready
    port: 8080
  initialDelaySeconds: 15
  periodSeconds: 5
```

#### 4. Volume Mount Issues
- PersistentVolume not available
- Permission issues on volumes
- Storage class misconfigured

**Solution:**
- Verify PVC is bound: `kubectl get pvc -n namespace`
- Check volume permissions
- Ensure storage class exists

### Remediation Steps

1. **Immediate Fix:**
   - Delete the pod to trigger fresh restart
   - Scale down replica to 0, then back up
   - Rollback to previous working version

2. **Investigate:**
   - Examine logs thoroughly
   - Check for OOMKilled in events
   - Review deployment configuration
   - Verify all required resources exist

3. **Permanent Fix:**
   - Adjust resource limits if OOMKilled
   - Fix application bugs identified in logs
   - Update probes if timing issues
   - Correct volume configurations

### Prevention
- Test deployments in staging first
- Set appropriate resource requests/limits
- Implement proper health check endpoints
- Monitor pod restart metrics
- Use init containers for dependency checks

---

## Service Not Accessible

### Symptoms
- Cannot reach application via Service
- Connection refused or timeout
- DNS resolution fails
- Load balancer not responding

### Diagnosis
```bash
# Check service
kubectl get svc -n namespace
kubectl describe svc service-name -n namespace

# Check endpoints
kubectl get endpoints service-name -n namespace

# Check pods
kubectl get pods -n namespace -l app=your-app

# Test from within cluster
kubectl run -it --rm debug --image=busybox --restart=Never -- wget -O- service-name:port
```

### Common Issues

1. **No Endpoints**
   - Selector doesn't match pod labels
   - No pods running
   - Pods not ready

2. **Port Mismatch**
   - Service port ≠ container port
   - targetPort incorrectly configured

3. **Network Policy**
   - NetworkPolicy blocking traffic
   - Firewall rules preventing access

### Solutions
- Verify selector matches: `kubectl get pods --show-labels`
- Check port configuration in deployment and service
- Review NetworkPolicies: `kubectl get networkpolicies`
- Ensure pods are in Ready state

### Impact
Critical - Users cannot access application, complete service outage
