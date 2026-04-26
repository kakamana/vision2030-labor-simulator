import "./globals.css";

export const metadata = {
  title: "Vision-2030 Labor-Market Simulator",
  description: "Agent-based scenario simulator for Dubai labor-market policy levers",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
