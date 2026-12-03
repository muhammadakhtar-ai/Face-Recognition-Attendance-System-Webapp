import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import Sidebar from "@/components/Sidebar";
import ToastProvider from "@/components/ToastProvider";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Visora | AI Face Attendance Platform",
  description: "Visora — AI-powered face recognition attendance for institutions.",
  icons: { icon: "/visora-mark.png", apple: "/visora-mark.png" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-slate-50 text-slate-900 antialiased flex min-h-screen`}>
        <ToastProvider>
          <Sidebar />
          <main className="flex-1 min-w-0 p-4 pt-20 md:p-8 overflow-y-auto max-w-7xl mx-auto w-full">
            {children}
          </main>
        </ToastProvider>
      </body>
    </html>
  );
}
