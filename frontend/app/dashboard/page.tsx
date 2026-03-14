"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";

import { SeverityChart } from "@/components/severity-chart";
import { ScanTimelineChart } from "@/components/scan-timeline-chart";
import { api } from "@/services/api";

interface Target {
  id: number;
  domain: string;
  verification_token: string;
  is_verified: boolean;
  created_at: string;
}

interface Scan {
  id: number;
  target_id: number;
  status: string;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

interface Finding {
  id: number;
  finding_type: string;
  endpoint: string;
  severity: string;
  confidence: number;
  description: string;
  evidence: string | null;
  remediation: string | null;
}

interface Metrics {
  total_scans: number;
  completed_scans: number;
  failed_scans: number;
  findings_by_severity: Record<string, number>;
}

export default function DashboardPage() {
  const [domain, setDomain] = useState("");
  const [selectedScanId, setSelectedScanId] = useState<number | null>(null);

  const metricsQuery = useQuery<Metrics>({
    queryKey: ["metrics"],
    queryFn: async () => (await api.get("/dashboard/metrics")).data
  });

  const targetsQuery = useQuery<Target[]>({
    queryKey: ["targets"],
    queryFn: async () => (await api.get("/targets")).data
  });

  const scansQuery = useQuery<Scan[]>({
    queryKey: ["scans"],
    queryFn: async () => (await api.get("/scans")).data,
    refetchInterval: 10000
  });

  const findingsQuery = useQuery<Finding[]>({
    queryKey: ["findings", selectedScanId],
    queryFn: async () => (await api.get(`/scans/${selectedScanId}/findings`)).data,
    enabled: selectedScanId !== null
  });

  const createTargetMutation = useMutation({
    mutationFn: async () => api.post("/targets", { domain }),
    onSuccess: () => {
      setDomain("");
      targetsQuery.refetch();
    }
  });

  const verifyTargetMutation = useMutation({
    mutationFn: async (targetId: number) => api.post(`/targets/${targetId}/verify`),
    onSuccess: () => targetsQuery.refetch()
  });

  const createScanMutation = useMutation({
    mutationFn: async (targetId: number) => api.post("/scans", { target_id: targetId }),
    onSuccess: () => {
      scansQuery.refetch();
      metricsQuery.refetch();
    }
  });

  const targetMap = useMemo(() => {
    const map = new Map<number, Target>();
    (targetsQuery.data || []).forEach((t) => map.set(t.id, t));
    return map;
  }, [targetsQuery.data]);

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-3">
        <div className="panel p-4">
          <p className="text-sm text-slate-400">Total scans</p>
          <h2 className="text-2xl font-semibold">{metricsQuery.data?.total_scans ?? 0}</h2>
        </div>
        <div className="panel p-4">
          <p className="text-sm text-slate-400">Completed</p>
          <h2 className="text-2xl font-semibold text-green-300">{metricsQuery.data?.completed_scans ?? 0}</h2>
        </div>
        <div className="panel p-4">
          <p className="text-sm text-slate-400">Failed</p>
          <h2 className="text-2xl font-semibold text-red-300">{metricsQuery.data?.failed_scans ?? 0}</h2>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <div className="panel p-4">
          <h3 className="mb-3 text-lg font-semibold">Severity Distribution</h3>
          <SeverityChart dataMap={metricsQuery.data?.findings_by_severity || { Low: 0, Medium: 0, High: 0, Critical: 0 }} />
        </div>
        <div className="panel p-4">
          <h3 className="mb-3 text-lg font-semibold">Scan Timeline</h3>
          <ScanTimelineChart scans={scansQuery.data || []} />
        </div>
      </section>

      <section className="panel p-4 space-y-4">
        <h3 className="text-lg font-semibold">Targets</h3>
        <div className="flex gap-2">
          <input className="input" value={domain} onChange={(e) => setDomain(e.target.value)} placeholder="example.com" />
          <button className="btn-primary" onClick={() => createTargetMutation.mutate()} disabled={!domain.trim()}>
            Add Target
          </button>
        </div>

        <div className="space-y-3">
          {(targetsQuery.data || []).map((target) => (
            <div key={target.id} className="rounded-lg border border-slate-800 p-3">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">{target.domain}</p>
                  <p className="text-xs text-slate-400">
                    TXT: aegisscan-verification={target.verification_token}
                  </p>
                  <p className={`text-xs ${target.is_verified ? "text-green-300" : "text-amber-300"}`}>
                    {target.is_verified ? "Verified" : "Pending verification"}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button className="btn-muted" onClick={() => verifyTargetMutation.mutate(target.id)}>Verify</button>
                  <button className="btn-primary" disabled={!target.is_verified} onClick={() => createScanMutation.mutate(target.id)}>
                    Start Scan
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="panel p-4 space-y-4">
        <h3 className="text-lg font-semibold">Scans</h3>
        <div className="space-y-2">
          {(scansQuery.data || []).map((scan) => (
            <button
              key={scan.id}
              className="w-full rounded-lg border border-slate-800 p-3 text-left hover:border-brand-400"
              onClick={() => setSelectedScanId(scan.id)}
            >
              <div className="flex items-center justify-between">
                <p>#{scan.id} · {targetMap.get(scan.target_id)?.domain || scan.target_id}</p>
                <p className="text-sm text-slate-300">{scan.status}</p>
              </div>
              {scan.error_message && <p className="text-xs text-red-400">{scan.error_message}</p>}
            </button>
          ))}
        </div>
      </section>

      <section className="panel p-4 space-y-3">
        <h3 className="text-lg font-semibold">Findings {selectedScanId ? `for scan #${selectedScanId}` : ""}</h3>
        {!selectedScanId && <p className="text-sm text-slate-400">Select a scan to view findings.</p>}
        {(findingsQuery.data || []).map((finding) => (
          <div key={finding.id} className="rounded-lg border border-slate-800 p-3">
            <div className="flex items-center justify-between">
              <p className="font-medium">{finding.finding_type}</p>
              <p className="text-sm">{finding.severity} ({finding.confidence.toFixed(2)})</p>
            </div>
            <p className="text-xs text-slate-400">{finding.endpoint}</p>
            <p className="mt-1 text-sm text-slate-200">{finding.description}</p>
            {finding.remediation && <p className="mt-1 text-sm text-brand-200">Fix: {finding.remediation}</p>}
          </div>
        ))}
      </section>
    </div>
  );
}
