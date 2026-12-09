<?php
// Вставити в КІНЕЦЬ functions.php дочірньої теми (рядок <?php вище НЕ копіювати).

/* =========================================================================
 * Опис гібрида з готового HTML-файлу.
 * Файл кладеться в тему: wp-content/themes/virtue_premium-child/hybrids/<slug>.html
 * В описі товару пишеться лише шорткод: [mais_hybrid slug="epos"]
 * Візуальний редактор WordPress не може зіпсувати іконки й оформлення.
 * ========================================================================= */
add_shortcode( 'mais_hybrid', function ( $atts ) {
	$a    = shortcode_atts( array( 'slug' => '' ), $atts );
	$slug = sanitize_key( $a['slug'] );
	if ( '' === $slug ) {
		return '';
	}
	$file = get_stylesheet_directory() . '/hybrids/' . $slug . '.html';
	if ( ! is_readable( $file ) ) {
		return '';
	}
	return file_get_contents( $file );
} );

/* =========================================================================
 * Сторінка гібрида у вигляді лендингу (варіант Б).
 * Для товарів зі списку нижче: замість стандартного верху WooCommerce
 * (фото, назва, ціна) — фірмовий банер на всю ширину, під ним кнопки
 * «Купити в 1 клік» і дзвінок, далі опис без вкладки «Опис».
 * Файли: wp-content/themes/virtue_premium-child/hybrids/<slug>-hero.html (банер)
 *        і <slug>.html (опис, в товарі — шорткод [mais_hybrid slug="<slug>"]).
 * Новий гібрид = новий рядок у списку + два файли.
 * ========================================================================= */
function mais_landing_map() {
	return array(
		13021 => 'epos', // ДМС Епос
	);
}

function mais_landing_slug( $product_id ) {
	$map  = mais_landing_map();
	$slug = isset( $map[ $product_id ] ) ? $map[ $product_id ] : '';
	if ( '' === $slug || ! is_readable( get_stylesheet_directory() . '/hybrids/' . $slug . '-hero.html' ) ) {
		return '';
	}
	return $slug;
}

add_action( 'wp', function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return;
	}
	$id   = get_queried_object_id();
	$slug = mais_landing_slug( $id );
	if ( '' === $slug ) {
		return;
	}

	add_filter( 'body_class', function ( $classes ) {
		$classes[] = 'mais-landing';
		return $classes;
	} );

	// Банер — над товаром.
	add_action( 'woocommerce_before_single_product', function () use ( $slug ) {
		echo file_get_contents( get_stylesheet_directory() . '/hybrids/' . $slug . '-hero.html' );
	}, 20 );

	// Стандартний верх: прибираємо фото, назву (H1 є в банері), ціну, короткий опис, мета.
	remove_action( 'woocommerce_before_single_product_summary', 'woocommerce_show_product_sale_flash', 10 );
	remove_action( 'woocommerce_before_single_product_summary', 'woocommerce_show_product_images', 20 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_title', 5 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_rating', 10 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_price', 10 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_excerpt', 20 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_meta', 40 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_sharing', 50 );

	// Поруч із «Купити в 1 клік» — кнопка дзвінка.
	add_action( 'woocommerce_single_product_summary', function () {
		echo '<a class="mais-call" href="tel:0800302215">☎ 0 800 30-22-15</a>'
			. '<span class="mais-call-note">безкоштовно по Україні</span>';
	}, 35 );

	// Опис — одразу, без вкладки «Опис».
	add_filter( 'woocommerce_product_tabs', function ( $tabs ) {
		unset( $tabs['description'] );
		return $tabs;
	}, 98 );
	add_action( 'woocommerce_after_single_product_summary', function () use ( $id ) {
		echo '<div class="mais-landing-content">' . apply_filters( 'the_content', get_post_field( 'post_content', $id ) ) . '</div>';
	}, 5 );

	add_action( 'wp_head', function () {
		$f = esc_url( get_stylesheet_directory_uri() . '/hybrids/fonts/montserrat-800-' );
		echo '<link rel="preload" href="' . $f . 'cyrillic.woff2" as="font" type="font/woff2" crossorigin>';
		echo '<style id="mais-landing-css">
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(' . $f . 'cyrillic-ext.woff2) format("woff2");unicode-range:U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(' . $f . 'cyrillic.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(' . $f . 'latin.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
.mais-landing .product-img-case,.mais-landing .product_title,.mais-landing .summary .price,.mais-landing .product_meta{display:none!important}
.mais-landing .product-summary-case{width:100%!important;float:none!important}
.mais-landing .summary{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:-12px 0 28px}
.mais-landing .summary form.cart{margin:0!important}
.mais-landing .summary .awooc-custom-order{background:#0b3b29!important;color:#fff!important;border:0!important;border-radius:30px!important;padding:14px 28px!important;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-transform:none!important}
.mais-landing .mais-call{display:inline-block;background:#f2c200;color:#0b3b29!important;border-radius:30px;padding:12px 26px;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif;text-decoration:none!important}
.mais-landing .mais-call-note{font-size:13px;color:#555}
</style>';
	} );
} );
