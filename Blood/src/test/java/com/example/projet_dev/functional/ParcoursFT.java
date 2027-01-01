package com.example.projet_dev.functional;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.assertj.core.api.Assertions.assertThat;

class ParcoursFT {

    private static final String APP = env("BASE_URL", "http://localhost:8082");
    private static final String KEYCLOAK = env("KEYCLOAK_URL", "http://localhost:8180");
    private final HttpClient client = HttpClient.newHttpClient();

    private static String env(String name, String parDefaut) {
        String v = System.getenv(name);
        return v == null || v.isBlank() ? parDefaut : v;
    }

    @Test
    void scenario1_accesProtege() throws Exception {
        assertThat(envoyer("GET", "/api/me", null, null).statusCode()).isEqualTo(401);
        assertThat(envoyer("GET", "/api/me", "faux.token.ici", null).statusCode()).isEqualTo(401);
        assertThat(envoyer("GET", "/api/stocks", token(), null).statusCode()).isEqualTo(403);
    }

    @Test
    void scenario2_leDonneurCompleteSonProfilEtDevientEligible() throws Exception {
        String token = token();

        HttpResponse<String> me = envoyer("GET", "/api/me", token, null);
        assertThat(me.statusCode()).isEqualTo(200);
        assertThat(me.body()).contains("\"role\":\"DONNEUR\"");
        String id = extraire(me.body(), "\"id\":(\\d+)");

        HttpResponse<String> profil = envoyer("PUT", "/api/donneurs/" + id + "/profil", token,
                "{\"sexe\":\"M\",\"dateNaissance\":\"1995-01-01\",\"poids\":72,\"hemoglobine\":14,\"groupeSanguin\":\"O+\"}");
        assertThat(profil.statusCode()).isEqualTo(200);

        HttpResponse<String> eligibilite = envoyer("GET", "/api/donneurs/" + id + "/eligibilite", token, null);
        assertThat(eligibilite.statusCode()).isEqualTo(200);
        assertThat(eligibilite.body()).contains("\"eligible\":true");
    }

    private HttpResponse<String> envoyer(String method, String path, String token, String body)
            throws IOException, InterruptedException {
        HttpRequest.Builder req = HttpRequest.newBuilder(URI.create(APP + path))
                .method(method, body == null ? HttpRequest.BodyPublishers.noBody()
                        : HttpRequest.BodyPublishers.ofString(body));
        if (token != null) req.header("Authorization", "Bearer " + token);
        if (body != null) req.header("Content-Type", "application/json");
        return client.send(req.build(), HttpResponse.BodyHandlers.ofString());
    }

    private String token() throws IOException, InterruptedException {
        String password = System.getenv("FT_PASSWORD");
        assertThat(password).as("variable d'environnement FT_PASSWORD").isNotBlank();
        String form = "grant_type=password&client_id=blood-tests"
                + "&username=" + URLEncoder.encode(env("FT_USERNAME", "donneur@bloodcare.tn"), StandardCharsets.UTF_8)
                + "&password=" + URLEncoder.encode(password, StandardCharsets.UTF_8);
        HttpRequest req = HttpRequest.newBuilder(URI.create(KEYCLOAK + "/realms/blood/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(form)).build();
        HttpResponse<String> res = client.send(req, HttpResponse.BodyHandlers.ofString());
        assertThat(res.statusCode()).as(res.body()).isEqualTo(200);
        return extraire(res.body(), "\"access_token\":\"([^\"]+)\"");
    }

    private static String extraire(String texte, String regex) {
        Matcher m = Pattern.compile(regex).matcher(texte);
        assertThat(m.find()).as(texte).isTrue();
        return m.group(1);
    }
}