FROM node:18-alpine AS build

WORKDIR /app

# Copiar package files
COPY package*.json ./

# Instalar dependencias
RUN npm install

# Copiar código fuente
COPY . .

# Construir aplicación
RUN npm run build

# Stage de producción
FROM node:18-alpine

WORKDIR /app

# Instalar servidor simple
RUN npm install -g serve

# Copiar build desde stage anterior
COPY --from=build /app/build ./build

EXPOSE 3000

CMD ["serve", "-s", "build", "-l", "3000"]