'use client'

import { QueryClient, QueryClientProvider as RQProvider } from 'react-query'
import { ReactNode } from 'react'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
})

export function QueryClientProvider({ children }: { children: ReactNode }) {
  return <RQProvider client={queryClient}>{children}</RQProvider>
}
