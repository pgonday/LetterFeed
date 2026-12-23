# Dockerfile for Next.js frontend

# 1. Build Stage
FROM node:26.15.1-alpine AS builder
WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy the rest of the application
COPY . .

# Build the Next.js application, then drop the development packages
RUN npm run build && npm prune --omit=dev

# 2. Production Stage
FROM node:26.15.1-alpine
WORKDIR /app

# Copy the built application from the builder stage
# Next.js writes its cache there
COPY --from=builder --chown=node:node /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/node_modules ./node_modules

USER node

# Expose the port the app runs on
EXPOSE 3000

# Start the application
CMD ["npm", "start"]
