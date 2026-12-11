
import {
  Activity,
  AlertTriangle,
  CheckCircle,
  Wrench,
} from "lucide-react";

const stats = [
  { title: "Total Machines", value: "120", icon: Activity },
  { title: "Healthy Machines", value: "96", icon: CheckCircle },
  { title: "Machines at Risk", value: "18", icon: AlertTriangle },
  { title: "Maintenance Required", value: "6", icon: Wrench },
];

const machines = [
  { id: "M-001", type: "CNC", health: "Critical", vibration: "5.8" },
  { id: "M-002", type: "Hydraulic Press", health: "Warning", vibration: "4.1" },
  { id: "M-003", type: "Compressor", health: "Healthy", vibration: "2.2" },
  { id: "M-004", type: "CNC", health: "Healthy", vibration: "2.5" },
];

export default function Dashboard() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Factory Overview
        </h1>
        <p className="text-gray-500 mt-1">
          Monitor machine health and industrial reliability.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
        {stats.map((stat) => {
          const Icon = stat.icon;

          return (
            <div key={stat.title} className="bg-white p-5 rounded-xl border">
              <div className="flex justify-between">
                <p className="text-sm text-gray-500">{stat.title}</p>
                <Icon size={20} className="text-blue-600" />
              </div>

              <h2 className="text-3xl font-bold mt-4">{stat.value}</h2>
            </div>
          );
        })}
      </div>

      <div className="bg-white rounded-xl border p-6">
        <h2 className="font-semibold text-lg mb-5">
          Machine Health Overview
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-gray-500 border-b">
              <tr>
                <th className="py-3">Machine ID</th>
                <th>Machine Type</th>
                <th>Vibration (mm/s)</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              {machines.map((machine) => (
                <tr key={machine.id} className="border-b last:border-0">
                  <td className="py-4 font-medium">{machine.id}</td>
                  <td>{machine.type}</td>
                  <td>{machine.vibration}</td>
                  <td>
                    <span className={`px-3 py-1 rounded-full text-xs ${
                      machine.health === "Critical"
                        ? "bg-red-100 text-red-700"
                        : machine.health === "Warning"
                        ? "bg-yellow-100 text-yellow-700"
                        : "bg-green-100 text-green-700"
                    }`}>
                      {machine.health}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
