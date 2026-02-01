import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'CodeCheck - Building Energy Compliance',
  description: 'Check your building against NECB 2020 and ASHRAE 90.1-2019 energy codes. Get instant compliance probability and improvement recommendations.',
  keywords: 'building code, energy compliance, NECB 2020, ASHRAE 90.1, Canada, energy efficiency',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">
        {children}
      </body>
    </html>
  )
}
