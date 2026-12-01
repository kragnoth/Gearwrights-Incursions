#version 150

// "Sanguine Rot" - reddened sight. Colour drains toward blood red (light stays readable, no crushed blacks),
// deepening into a dark red vignette at the edges, with a slow faint pulse and barely-there grain.

uniform sampler2D DiffuseSampler;
uniform vec2 InSize;
uniform float Time;
uniform float Strength;
uniform float Grain;

in vec2 texCoord;
out vec4 fragColor;

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
    vec3 c = texture(DiffuseSampler, texCoord).rgb;
    float l = dot(c, vec3(0.299, 0.587, 0.114));

    vec3 blood = vec3(l * 1.25 + 0.03, l * 0.52, l * 0.46);          // luminance mapped onto a red ramp
    float pulse = 0.5 + 0.5 * sin(Time * 6.2831853 * 2.0);
    vec3 g = mix(c, blood, 0.38 + 0.04 * pulse);                     // reddened, not monochrome

    float n = hash(floor(texCoord * InSize) + vec2(floor(Time * 24.0) * 17.0, floor(Time * 24.0) * 31.0)) - 0.5;
    g += n * Grain;

    vec2 d = texCoord - 0.5;
    float v = smoothstep(0.30, 0.95, length(d) * 1.3);
    g = mix(g, g * vec3(0.62, 0.16, 0.14), v * (0.55 + 0.08 * pulse)); // dark red vignette

    fragColor = vec4(clamp(mix(c, g, Strength), 0.0, 1.0), 1.0);
}
