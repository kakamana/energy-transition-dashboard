import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Global Energy Transition Dashboard",
  description:
    "Fifty years of fuel mix across 200 countries, told through scrollytelling.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-neutral-50 text-neutral-900 antialiased">
        {children}
      </body>
    </html>
  );
}
