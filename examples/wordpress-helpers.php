<?php
/**
 * WordPress / WooCommerce helpers — Hisham Ramadan
 * Real patterns used in Arabic RTL stores: Arabic-Indic numerals,
 * EGP price formatting, WhatsApp order links, and a cached REST endpoint.
 */

declare(strict_types=1);

/** Convert Western digits to Arabic-Indic digits for Arabic storefronts. */
function hr_arabic_digits(string $text): string
{
    return strtr($text, [
        '0' => '٠', '1' => '١', '2' => '٢', '3' => '٣', '4' => '٤',
        '5' => '٥', '6' => '٦', '7' => '٧', '8' => '٨', '9' => '٩',
    ]);
}

/** Format an EGP amount the way Egyptian customers expect to read it. */
function hr_format_egp(float $amount, bool $arabic_digits = false): string
{
    $formatted = number_format($amount, 0, '.', ',') . ' ج.م';
    return $arabic_digits ? hr_arabic_digits($formatted) : $formatted;
}

/** Build a wa.me deep link with a prefilled Arabic order message. */
function hr_whatsapp_order_link(string $phone, string $product, float $price): string
{
    $phone = preg_replace('/\D+/', '', $phone);
    $message = sprintf('أهلاً، عاوز أطلب: %s بسعر %s', $product, hr_format_egp($price));
    return 'https://wa.me/' . $phone . '?text=' . rawurlencode($message);
}

/**
 * Shortcode: [hr_offer price="1500" items="6"] renders an offer box
 * with per-kilo math — the kind of box used in food campaigns.
 */
function hr_offer_shortcode(array $atts): string
{
    $atts = shortcode_atts(['price' => '0', 'items' => '1', 'label' => 'العرض'], $atts, 'hr_offer');
    $price = (float) $atts['price'];
    $items = max(1, (int) $atts['items']);
    $per_item = $price / $items;

    ob_start(); ?>
    <div class="hr-offer" dir="rtl">
        <strong><?php echo esc_html($atts['label']); ?>:</strong>
        <?php echo esc_html(hr_format_egp($price)); ?>
        <span>(<?php echo esc_html(hr_format_egp($per_item)); ?> للكيلو)</span>
    </div>
    <?php
    return (string) ob_get_clean();
}
add_shortcode('hr_offer', 'hr_offer_shortcode');

/** Cached REST endpoint: latest published posts, 5-minute transient cache. */
function hr_register_latest_posts_route(): void
{
    register_rest_route('hr/v1', '/latest', [
        'methods' => 'GET',
        'permission_callback' => '__return_true',
        'callback' => static function (): WP_REST_Response {
            $cached = get_transient('hr_latest_posts');
            if ($cached !== false) {
                return new WP_REST_Response($cached, 200);
            }
            $posts = get_posts(['numberposts' => 10, 'post_status' => 'publish']);
            $data = array_map(static fn (WP_Post $p): array => [
                'id' => $p->ID,
                'title' => get_the_title($p),
                'url' => get_permalink($p),
                'date' => get_the_date('c', $p),
            ], $posts);
            set_transient('hr_latest_posts', $data, 5 * MINUTE_IN_SECONDS);
            return new WP_REST_Response($data, 200);
        },
    ]);
}
add_action('rest_api_init', 'hr_register_latest_posts_route');

/** Add a Cairo-timezone "published x hours ago" label in Arabic. */
function hr_time_ago_ar(int $timestamp): string
{
    $diff = time() - $timestamp;
    if ($diff < 3600) {
        return 'منذ ' . max(1, (int) floor($diff / 60)) . ' دقيقة';
    }
    if ($diff < 86400) {
        return 'منذ ' . (int) floor($diff / 3600) . ' ساعة';
    }
    return 'منذ ' . (int) floor($diff / 86400) . ' يوم';
}

/** Sanitize and store a lead from a landing-page form (nonce + honeypot). */
function hr_handle_lead(): void
{
    if (!isset($_POST['hr_nonce']) || !wp_verify_nonce($_POST['hr_nonce'], 'hr_lead')) {
        wp_send_json_error(['message' => 'invalid nonce'], 403);
    }
    if (!empty($_POST['website'])) { // honeypot filled => bot
        wp_send_json_success(['message' => 'ok']);
    }
    $name = sanitize_text_field($_POST['name'] ?? '');
    $phone = preg_replace('/\D+/', '', $_POST['phone'] ?? '');
    if ($name === '' || strlen($phone) < 10) {
        wp_send_json_error(['message' => 'بيانات ناقصة'], 422);
    }
    $id = wp_insert_post([
        'post_type' => 'hr_lead',
        'post_title' => $name . ' — ' . $phone,
        'post_status' => 'private',
    ]);
    wp_send_json_success(['id' => $id]);
}
add_action('wp_ajax_nopriv_hr_lead', 'hr_handle_lead');
add_action('wp_ajax_hr_lead', 'hr_handle_lead');
