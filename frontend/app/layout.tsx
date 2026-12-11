import "./globals.css";
// import Sidebar from "@/components/Sidebar";
import Navbar from "./Components/Navbar";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-gray-50">
        <div className="flex min-h-screen">
          {/* <Sidebar /> */}

          <main className="flex-1 min-w-0">
            <Navbar />
            <div className="p-8">{children}</div>
          </main>
        </div>
      </body>
    </html>
  );
}