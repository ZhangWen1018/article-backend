package ai4edu.bjzgca.bjedu.cn.sfgateway.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@ConfigurationProperties(prefix = "sf-auth")
@Data
public class SfAuthorizationProperties {

    private String secret;

    private String algorithm;
}
