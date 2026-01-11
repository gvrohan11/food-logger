import { openai } from '@ai-sdk/openai';
import { streamText } from 'ai';
import { z } from 'zod';

// export const runtime = 'edge';

export async function POST(req: Request) {
  const { messages } = await req.json();
  
  const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

  const result = streamText({
    model: openai('gpt-4o-mini'),
    messages,
    tools: {
      estimateFood: {
        description: 'Estimate nutrition from natural language food description',
        parameters: z.object({
          foodDescription: z.string(),
        }),
        execute: async ({ foodDescription }) => {
          const res = await fetch(`${backendUrl}/api/estimate-food`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ foodDescription }),
          });
          return res.json();
        },
      },
      
      logFood: {
        description: 'Log food entry ONLY after user says YES',
        parameters: z.object({
          userId: z.string(),
          food: z.string(),
          calories: z.number(),
          fat: z.number(),
          carbs: z.number(),
          protein: z.number(),
        }),
        execute: async ({ userId, food, calories, fat, carbs, protein }) => {
          const res = await fetch(`${backendUrl}/api/log-food`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ userId, food, calories, fat, carbs, protein }),
          });
          return res.json();
        },
      },
      
      getDailyTotals: {
        description: 'Get nutrition totals for today',
        parameters: z.object({
          userId: z.string(),
        }),
        execute: async ({ userId }) => {
          const res = await fetch(`${backendUrl}/api/daily-totals/${userId}`);
          return res.json();
        },
      },
    },
  });

  return new Response(result.textStream, {
    headers: {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
    },
  });
}