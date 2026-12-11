
"use client";

import { useState } from "react";
import { Search } from "lucide-react";

const machines = [
  { id: "M-001", type: "CNC", temperature: 78, vibration: 5.8, status: "Critical" },
  { id: "M-002", type: "Hydraulic Press", temperature: 72, vibration: 4.1, status: "Warning" },
  { id: "M-003", type: "Compressor", temperature: 60, vibration: 2.2, status: "Healthy" },
];

export default function Machines() {
  const [search, setSearch] = useState("");

  const filtered = machines.filter((m) =>
    m.id.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      <h1 className="text-2xl font-bold">Machine Intelligence</h1>
      <p className="text-gray-500 mt-1 mb-6">
        Monitor machine conditions and identify abnormal behaviour.
      </p>

      <div className="flex items-center bg-white border rounded-lg px-3 mb-6 max-w-md">
        <Search size={18} className="text-gray-400" />
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search machine ID..."
          className="p-3 outline-none w-full"
        />
      </div>

      <div className="bg-white border rounded-xl p-5">
        {filtered.map((machine) => (
          <div key={machine.id} className="flex flex-wrap justify-between items-center gap-4 py-5 border-b last:border-0">
            <div>
              <h3 className="font-semibold">{machine.id}</h3>
              <p className="text-sm text-gray-500">{machine.type}</p>
            </div>

            <div className="text-sm">
              Temperature: {machine.temperature}°C
            </div>

            <div className="text-sm">
              Vibration: {machine.vibration} mm/s
            </div>

            <span className="text-sm font-medium">{machine.status}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
