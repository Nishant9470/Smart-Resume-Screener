# Free deployment

This project is prepared for a no-cost, hobby/demo deployment. It does not require a paid plan, custom domain, or payment method, but it does require the project owner to sign in to hosting providers and set private environment variables.

## 1. Database — Supabase Free

1. Create a Free Supabase project and obtain its PostgreSQL connection string.
2. Do not place that URL in Git or in frontend variables.
3. Use it as `DATABASE_URL` on Render.

## 2. API — Render Free

1. Sign in to Render and select **New → Blueprint** for this GitHub repository.
2. Render reads `render.yaml` and creates the free FastAPI service.
3. Set `DATABASE_URL` to the Supabase PostgreSQL URL.
4. Set `CORS_ORIGINS` after creating the Vercel frontend, for example `https://smart-resume-screener.vercel.app`.
5. Set `OPENAI_API_KEY` only if LLM-backed extraction is desired; leave it absent to use the safe local fallback.
6. Deploy, then verify `https://<service>.onrender.com/health` and `/docs`.

## 3. Frontend — Vercel Hobby

1. Import the same GitHub repository into Vercel.
2. Set the project root directory to `frontend`.
3. Add build environment variable `VITE_API_URL=https://<service>.onrender.com/api`.
4. Deploy and copy the generated `*.vercel.app` URL.
5. Update Render's `CORS_ORIGINS` to that exact frontend URL and redeploy the API.

## 4. Final verification

From the deployed frontend, create the sample job, upload the valid synthetic resumes, run evaluation, open Ravi Mehta, and save a human review. Verify the browser network panel shows requests going to the Render URL rather than localhost.

## Free-tier limitations

- Render Free web services spin down after 15 minutes idle and may need about a minute to wake.
- Render says its free Postgres expires after 30 days, which is why this setup uses external free Postgres.
- Free providers impose changing quota, sleep, and inactivity limits. Review their current policies before sharing the project broadly.
