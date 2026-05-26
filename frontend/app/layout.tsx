import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SaaS MVP",
  description: "Production-grade multi-tenant SaaS MVP",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
