"use client";

import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip
} from "chart.js";
import { Line } from "react-chartjs-2";

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale, Tooltip, Legend);

interface ScanItem {
  id: number;
  created_at: string;
}

export function ScanTimelineChart({ scans }: { scans: ScanItem[] }) {
  const daily = new Map<string, number>();

  scans.forEach((scan) => {
    const date = new Date(scan.created_at).toISOString().split("T")[0];
    daily.set(date, (daily.get(date) || 0) + 1);
  });

  const labels = Array.from(daily.keys()).sort();
  const values = labels.map((k) => daily.get(k) || 0);

  const data = {
    labels,
    datasets: [
      {
        label: "Scans",
        data: values,
        borderColor: "#2dd4bf",
        backgroundColor: "rgba(45, 212, 191, 0.2)",
        tension: 0.3
      }
    ]
  };

  return <Line data={data} />;
}
