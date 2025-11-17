# Dockerfile for Next.js frontend
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy project files
COPY . .

# Build the application (for production)
# RUN npm run build

EXPOSE 3000

# Development command (override in docker-compose)
CMD ["npm", "run", "dev"]
