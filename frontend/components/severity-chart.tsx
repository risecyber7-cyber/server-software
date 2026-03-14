"use client";

import {
  ArcElement,
  Chart as ChartJS,
  Legend,
  Tooltip,
} from "chart.js";
import { Pie } from "react-chartjs-2";

ChartJS.register(ArcElement, Tooltip, Legend);

export function SeverityChart({ dataMap }: { dataMap: Record<string, number> }) {
  const data = {
    labels: Object.keys(dataMap),
    datasets: [
      {
        data: Object.values(dataMap),
        backgroundColor: ["#22c55e", "#f59e0b", "#ef4444", "#b91c1c"],
        borderColor: "#0f172a",
        borderWidth: 1
      }
    ]
  };

  return <Pie data={data} />;
}
