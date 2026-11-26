import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FinRisk-Num | Motor Cuantitativo de Riesgo Financiero",
  description:
    "Plataforma academica de analisis de riesgo financiero multi-ambito y multi-horizonte con Metodos Numericos implementados desde cero.",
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
