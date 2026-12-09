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


/* =========================================================================
 * Шрифт Mais Montserrat (ExtraBold) + оформлення вікна «Купити в 1 клік».
 * Файли шрифту: wp-content/themes/virtue_premium-child/hybrids/fonts/
 * Лише CSS: сама форма (Contact Form 7 №9465) і доставка заявок не змінюються.
 * ========================================================================= */
add_action( 'wp_head', function () {
	if ( ! function_exists( 'is_woocommerce' ) || ! is_woocommerce() ) return;
	$f   = esc_url( get_stylesheet_directory_uri() . '/hybrids/fonts/montserrat-800-' );
	$css = <<<'CSS'
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%cyrillic-ext.woff2) format("woff2");unicode-range:U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%cyrillic.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%latin.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
.blockMsgAwooc{max-width:460px!important;border-radius:22px!important;box-shadow:0 20px 60px rgba(0,0,0,.35)!important;overflow:hidden auto!important;text-align:left!important}
.blockMsgAwooc .awooc-close{position:absolute;top:14px;right:14px;z-index:3;width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.15);color:#fff;font:400 26px/34px Arial,sans-serif;text-align:center;cursor:pointer;transition:background .2s}
.blockMsgAwooc .awooc-close:hover{background:rgba(255,255,255,.3)}
.blockMsgAwooc .awooc-popup-inner{padding:0!important}
.blockMsgAwooc .awooc-popup-title{position:relative;overflow:hidden;margin:0!important;padding:30px 60px 26px 28px!important;background:#0b3b29;color:#fff!important;font:800 28px/1.15 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-align:left!important;border-top:6px solid #c4d40f}
.blockMsgAwooc .awooc-popup-title:before{content:"Замовлення насіння";display:block;margin-bottom:6px;color:#c4d40f;font:700 12px/1.2 Verdana,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase}
.blockMsgAwooc .awooc-popup-title:after{content:"Залиште номер — менеджер передзвонить, підкаже густоту для вашого регіону й порахує вартість.";display:block;margin-top:10px;color:#e8f0ea;font:400 14px/1.45 Verdana,Arial,sans-serif;letter-spacing:0;text-transform:none}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:before{content:"Заказ семян"}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:after{content:"Оставьте номер — менеджер перезвонит, подскажет густоту для вашего региона и рассчитает стоимость."}
.blockMsgAwooc .awooc-col-wrap{display:block!important;margin:0!important;padding:24px 28px 8px;background:#fff}
.blockMsgAwooc .awooc-col{width:100%!important;max-width:100%!important;flex:none!important;padding:0!important}
.blockMsgAwooc .columns-left:empty,.blockMsgAwooc .awooc-popup-price:empty,.blockMsgAwooc .awooc-popup-qty:empty{display:none!important}
.blockMsgAwooc .wpcf7-form p{margin:0!important}
.blockMsgAwooc .wpcf7-form br,.blockMsgAwooc .awooc-hidden-data{display:none!important}
.blockMsgAwooc .wpcf7-form-control-wrap{display:block;margin:0 0 12px}
.blockMsgAwooc input.wpcf7-text{width:100%!important;height:54px;box-sizing:border-box;padding:0 16px 0 50px!important;border:2px solid #d6d9d4!important;border-radius:14px!important;background:#f5f7f2 no-repeat 16px 50%/20px!important;color:#1d2b22!important;font:400 17px/1 Verdana,Arial,sans-serif!important;box-shadow:none!important;transition:border-color .2s,background-color .2s}
.blockMsgAwooc input.wpcf7-tel{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230b3b29'%3E%3Cpath d='M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z'/%3E%3C/svg%3E")!important}
.blockMsgAwooc input[name="awooc-text"]{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230b3b29'%3E%3Cpath d='M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zm0 2c-3.3 0-9 1.7-9 5v2h18v-2c0-3.3-5.7-5-9-5z'/%3E%3C/svg%3E")!important}
.blockMsgAwooc input.wpcf7-text:focus{outline:0;border-color:#c4d40f!important;background-color:#fff!important;box-shadow:0 0 0 4px rgba(196,212,15,.25)!important}
.blockMsgAwooc input.wpcf7-text::placeholder{color:#7a857d;opacity:1}
.blockMsgAwooc .wpcf7-not-valid{border-color:#e30613!important}
.blockMsgAwooc .wpcf7-not-valid-tip{margin:4px 0 0 4px;color:#e30613;font-size:13px}
.blockMsgAwooc input.wpcf7-submit{display:block;width:100%!important;height:58px;margin:6px 0 0!important;border:0!important;border-radius:30px!important;background:#f2c200!important;color:#0b3b29!important;font:800 20px/1 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-transform:none!important;cursor:pointer;box-shadow:0 6px 0 #c99f00!important;transition:transform .1s,box-shadow .1s}
.blockMsgAwooc input.wpcf7-submit:hover{background:#ffd21a!important}
.blockMsgAwooc input.wpcf7-submit:active{transform:translateY(4px);box-shadow:0 2px 0 #c99f00!important}
.blockMsgAwooc .wpcf7-spinner{display:none}
.blockMsgAwooc .submitting .wpcf7-spinner{display:block;margin:10px auto 0}
.blockMsgAwooc .wpcf7-response-output:empty{display:none}
.blockMsgAwooc .wpcf7-response-output{margin:12px 0 0!important;border-radius:12px;font-size:14px;text-align:center}
.blockMsgAwooc .wpcf7 form.sent .wpcf7-response-output{border-color:#c4d40f!important;background:#f5f9d6}
.blockMsgAwooc .awooc-popup-inner:after{content:"або телефонуйте безкоштовно: 0 800 30-22-15";display:block;padding:14px 28px 24px;color:#555;font:400 13px/1.4 Verdana,Arial,sans-serif;text-align:center;background:linear-gradient(90deg,#e30613 0 60px,#c4d40f 60px) bottom/100% 6px no-repeat}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-inner:after{content:"или звоните бесплатно: 0 800 30-22-15"}
@media (max-width:480px){.blockMsgAwooc{border-radius:18px!important}.blockMsgAwooc .awooc-popup-title{padding:24px 54px 20px 20px!important;font-size:24px!important}.blockMsgAwooc .awooc-col-wrap{padding:20px 20px 4px}}
CSS;
	echo '<style id="mais-popup-css">' . str_replace( '%F%', $f, $css ) . '</style>';
}, 20 );
