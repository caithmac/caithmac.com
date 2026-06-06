import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const reviews = defineCollection({
  loader: glob({ base: './src/content/reviews', pattern: '**/*.md' }),
  schema: z.object({
    title: z.string(),
    author: z.string(),
    shelf: z.enum(['read', 'currently-reading', 'to-read']),
    rating: z.number().min(0).max(5).default(0),
    dateRead: z.coerce.date().optional(),
    cover: z.string().url(),
    goodreadsId: z.string(),
    status: z.enum(['draft', 'published']).default('draft'),
    published: z.string().optional(),
  }),
});

export const collections = { reviews };
