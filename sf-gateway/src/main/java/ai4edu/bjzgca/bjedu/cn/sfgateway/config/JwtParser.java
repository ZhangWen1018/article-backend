package ai4edu.bjzgca.bjedu.cn.sfgateway.config;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jws;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;


@Component
@RequiredArgsConstructor
public class JwtParser {

    private final SfAuthorizationProperties sfAuthorizationProperties;

    public Jws<Claims> parseAccessToken(String accessToken) {
        var secretKey = Keys.hmacShaKeyFor(sfAuthorizationProperties.getSecret().getBytes(StandardCharsets.UTF_8));
        var parser = Jwts.parser().verifyWith(secretKey).build();
        return parser.parseSignedClaims(accessToken);
    }

}
