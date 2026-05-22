package com.app;

import static spark.Spark.*;
import java.nio.file.*;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;

import com.google.gson.Gson;
import com.google.gson.JsonObject;

public class Main {
    public static void main(String[] args) {
        port(4567);
        System.out.println("Servidor iniciado en el puerto 4567");
        Path uploadDir = Paths.get("uploads");
        uploadDir.toFile().mkdirs();
        staticFiles.externalLocation("uploads");

        post("/upload_json", (req, res) -> {
            Gson gson = new Gson();
            JsonObject data = gson.fromJson(req.body(), JsonObject.class);

            if (!data.has("filename") || !data.has("content")) {
                res.status(400);
                return "Faltan campos: 'filename' y 'content' requeridos.";
            }

            String filename = data.get("filename").getAsString();
            String base64 = data.get("content").getAsString();
            String modo = data.has("modo") ? data.get("modo").getAsString() : "rename";

            byte[] fileBytes = Base64.getDecoder().decode(base64);


            // Ruta final del archivo
            Path outPath = uploadDir.resolve(filename);

            if (Files.exists(outPath)) {
                if (modo.equals("rename")) {
                    String nombre = filename;
                    String extension = "";

                    int punto = filename.lastIndexOf('.');
                    if (punto != -1) {
                        nombre = filename.substring(0, punto);
                        extension = filename.substring(punto);
                    }

                    int contador = 1;
                    do {
                        String nuevoNombre = String.format("%s(%d)%s", nombre, contador, extension);
                        outPath = uploadDir.resolve(nuevoNombre);
                        contador++;
                    } while (Files.exists(outPath));
                }
            }

            Files.write(outPath, fileBytes);
            return "Archivo subido como: " + outPath.getFileName().toString();
        });

        get("/files", (req, res) -> {
            StringBuilder sb = new StringBuilder();
            try (DirectoryStream<Path> stream = Files.newDirectoryStream(uploadDir)) {
                for (Path path : stream) {
                    sb.append(path.getFileName().toString()).append("\n");
                }
            }
            return sb.toString();
        });

        delete("/delete/:filename", (req, res) -> {
            String filename = req.params("filename");
            Path filePath = uploadDir.resolve(filename);
            if (Files.exists(filePath)) {
                Files.delete(filePath);
                return "Archivo eliminado: " + filename;
            } else {
                res.status(404);
                return "Archivo no encontrado: " + filename;
            }
        });

        get("/resolve/:name", (req, res) -> {
            String name = req.params(":name");
            Map<String, String> tabla = new HashMap<>();
            tabla.put("servidorA", "http://161.132.37.85:4567");
            tabla.put("servidorB", "http://161.132.37.85:4568");

            return tabla.getOrDefault(name, "Servidor no encontrado.");
        });

        get("/download/:filename", (req, res) -> {
            String filename = req.params(":filename");
            Path filePath = uploadDir.resolve(filename).normalize();

            if (!filePath.startsWith(uploadDir) || !Files.exists(filePath)) {
                res.status(404);
                return "Archivo no encontrado";
            }

            res.type(Files.probeContentType(filePath));
            return Files.readAllBytes(filePath);
        });
    }
}
    