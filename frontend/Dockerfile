# ==========================================================
# CTF Utility Toolkit - Frontend Dockerfile
# ==========================================================

# Use Node.js to build and serve the Vite application
FROM node:22-alpine

# Set the working directory inside the container
WORKDIR /app

# Copy package files first
# This allows Docker to cache npm dependencies.
COPY package*.json ./

# Install frontend dependencies
RUN npm ci

# Copy the rest of the frontend source code
COPY . .

# Build the React/Vite application
RUN npm run build

# Vite preview server uses port 4173
EXPOSE 4173

# Start the production preview server
CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0", "--port", "4173"]