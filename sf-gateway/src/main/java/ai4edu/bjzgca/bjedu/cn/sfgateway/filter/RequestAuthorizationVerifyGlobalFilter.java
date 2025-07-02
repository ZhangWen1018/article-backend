package ai4edu.bjzgca.bjedu.cn.sfgateway.filter;

import ai4edu.bjzgca.bjedu.cn.sfgateway.config.JwtParser;
import ai4edu.bjzgca.bjedu.cn.sfgateway.request.MutableHeadersServletRequestWrapper;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.Date;
import java.util.Set;

@Order(Ordered.HIGHEST_PRECEDENCE)
@Configuration(proxyBeanMethods = false)
@RequiredArgsConstructor
public class RequestAuthorizationVerifyGlobalFilter extends OncePerRequestFilter {

    private final JwtParser jwtParser;

    static private final String unauthorizedBody = "{\"data\": null, \"code\": -401, \"msg\": \"请求中缺少 token\"}";

    // 所有无需认证的 path 集合
    static private final Set<String> uncheckSet = Set.of(
            "/sci-friend/user/user-sign-in",            // 用户注册接口
            "/sci-friend/user/user-login-by-pwd",       // 用户登陆
            "/sci-friend/user/user-refresh-token",      // 刷新 access token
            "/sci-friend/docs",                         // OpenAPI 文档界面
            "/sci-friend/openapi.json"                  // OpenAPI 说明信息
    );


    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain filterChain) throws IOException, ServletException {
        // 检查是否无需认证
        var servletPath = request.getServletPath();
        if (uncheckSet.contains(servletPath)) {
            filterChain.doFilter(request, response);
            return;
        }
        // 获取 access token
        var accessToken = request.getHeader("X-Sf-Token");
        if (accessToken == null) {
            writeUnauthorizedResponse(response);
        } else {
            // 解析 access token 并获得相关数据
            var claim = jwtParser.parseAccessToken(accessToken);
            var payload = claim.getPayload();
            var exp = payload.getExpiration();
            if (exp.before(new Date())) {
                writeUnauthorizedResponse(response);
                return;
            }
            String uid = payload.getSubject();
            String username = (String) payload.get("sf_un");
            String role = (String) payload.get("sf_role");
            var newRequest = addUserHeaders(request, uid, username, role);
            filterChain.doFilter(newRequest, response);
        }
    }

    private MutableHeadersServletRequestWrapper addUserHeaders(HttpServletRequest request, String uid, String username, String role) {
        MutableHeadersServletRequestWrapper wrappedRequest = new MutableHeadersServletRequestWrapper(request);
        wrappedRequest.addHeader("X-Sf-Un", username);
        wrappedRequest.addHeader("X-Sf-Uid", uid);
        wrappedRequest.addHeader("X-Sf-Role", role);
        return wrappedRequest;
    }

    private void writeUnauthorizedResponse(HttpServletResponse response) throws IOException {
        response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
        response.setContentType("application/json");
        response.setCharacterEncoding("UTF-8");
        response.getWriter().write(unauthorizedBody);
    }
}
