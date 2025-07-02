package ai4edu.bjzgca.bjedu.cn.sfgateway.request;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletRequestWrapper;

import java.util.Collections;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.Map;

public class MutableHeadersServletRequestWrapper extends HttpServletRequestWrapper {

    private final Map<String, String> customHeaders;

    public MutableHeadersServletRequestWrapper(HttpServletRequest request) {
        super(request);
        this.customHeaders = new HashMap<>();
    }

    // 添加或覆盖一个头部
    public void addHeader(String name, String value) {
        this.customHeaders.put(name, value);
    }

    @Override
    public String getHeader(String name) {
        // 如果自定义头部中存在，则返回自定义值
        if (customHeaders.containsKey(name)) {
            return customHeaders.get(name);
        }
        return super.getHeader(name);
    }

    @Override
    public Enumeration<String> getHeaderNames() {
        // 合并原有头部和自定义头部
        Map<String, String> combinedHeaders = new HashMap<>();
        Enumeration<String> originalHeaderNames = super.getHeaderNames();
        if (originalHeaderNames != null) {
            while (originalHeaderNames.hasMoreElements()) {
                String headerName = originalHeaderNames.nextElement();
                combinedHeaders.put(headerName, super.getHeader(headerName));
            }
        }
        combinedHeaders.putAll(customHeaders);
        return Collections.enumeration(combinedHeaders.keySet());
    }

    @Override
    public Enumeration<String> getHeaders(String name) {
        if (customHeaders.containsKey(name)) {
            return Collections.enumeration(Collections.singletonList(customHeaders.get(name)));
        }
        return super.getHeaders(name);
    }
}
