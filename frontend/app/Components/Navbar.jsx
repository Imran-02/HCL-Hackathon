
import { Bell, Search } from "lucide-react";

export default function Navbar() {
  return (
    <header className="h-16 bg-white border-b flex items-center justify-between px-8">
      <div>
        <h2 className="font-semibold text-gray-800">
          Industrial Operations
        </h2>
        <p className="text-xs text-gray-500">Chennai Plant</p>
      </div>

      <div className="flex items-center gap-5">
        <Search className="text-gray-500" />
        <Bell className="text-gray-500" />
        <div className="w-9 h-9 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-semibold">
          PM
        </div>
      </div>
    </header>
  );
}
