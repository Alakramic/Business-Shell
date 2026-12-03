import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Business Shell | Simulador de Riesgo Financiero",
  description:
    "Simulador de riesgo financiero multi-ámbito y multi-horizonte con métodos numéricos implementados desde cero.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body className="min-h-screen bg-slate-50 text-slate-900 font-sans">
        {children}
      </body>
    </html>
  );
}
