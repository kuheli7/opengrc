FROM node:22-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
# Where Next.js finds Django. It is fixed when the app is built.
ENV API_URL=http://web:8000 NEXT_TELEMETRY_DISABLED=1
RUN npm run build
CMD ["npm", "start"]
