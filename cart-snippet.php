<?php
/* ==========================================================================
 * MAIS — кошик на сторінках гібридів (для подій Google Ads: add_to_cart, begin_checkout, purchase)
 *
 * У WooCommerce в товарів гібридів порожня ціна, тому товар «не можна купити»: немає кнопки кошика,
 * а плагін Google for WooCommerce (GLA) передає в Google Ads value = 0.
 * Цей блок бере ціну з того самого джерела, що й розмітка schema.org і сторінка цін —
 * hybrids/schema-hybrids.json (оновлюється разом із цінами), і віддає її WooCommerce:
 *   • ціна є лише для країн, де ціни показуються (mais_show_prices: UA, US, MD, RO, пошукові боти);
 *     для інших відвідувачів ціна порожня — товар не купується, лишається «Купити в 1 клік» і телефон;
 *   • ціна, вписана в адмінці товару, має пріоритет над файлом;
 *   • ru/en/hu-версії товару беруть ціну українського (Polylang).
 * Вставити в кінець functions.php дочірньої теми ПІСЛЯ блоків цін (mais_show_prices) і schema (mais_schema_data).
 * ========================================================================== */

function mais_cart_file_price( $product_id ) {
	if ( ! function_exists( 'mais_schema_data' ) ) {
		return null;
	}
	$d  = mais_schema_data();
	$id = (int) $product_id;
	if ( ! isset( $d[ (string) $id ] ) && function_exists( 'pll_get_post' ) ) {
		$uk = pll_get_post( $id, 'uk' );
		if ( $uk ) {
			$id = (int) $uk;
		}
	}
	$p = isset( $d[ (string) $id ]['offer']['price'] ) ? (string) $d[ (string) $id ]['offer']['price'] : '';
	return preg_match( '/^\d+(\.\d+)?$/', $p ) ? $p : null;
}

function mais_cart_price( $price, $product ) {
	$file = mais_cart_file_price( $product->get_id() );
	if ( null === $file ) {
		return $price;                       // не гібрид із файлу — нічого не змінюємо
	}
	if ( function_exists( 'mais_show_prices' ) && ! mais_show_prices() ) {
		return '';                           // ціни цій країні не показуємо — і купити не можна
	}
	return ( '' !== (string) $price && (float) $price > 0 ) ? $price : $file;
}
add_filter( 'woocommerce_product_get_price', 'mais_cart_price', 20, 2 );
add_filter( 'woocommerce_product_get_regular_price', 'mais_cart_price', 20, 2 );

/* Підпис біля кількості: рахуємо в мішках */
add_action( 'woocommerce_after_add_to_cart_quantity', function () {
	global $product;
	if ( $product && null !== mais_cart_file_price( $product->get_id() ) ) {
		echo '<span class="mais-qty-unit">мішків<br><small>по 80 000 насінин</small></span>';
	}
} );

/* Текст кнопки: «Додати в кошик» (на мові сторінки) — замінює попередній фільтр «Купити» */
remove_filter( 'woocommerce_product_single_add_to_cart_text', 'woo_new_text_for_butt_cart' );
add_filter( 'woocommerce_product_single_add_to_cart_text', function () {
	$lang  = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
	$texts = array( 'uk' => 'Додати в кошик', 'ru' => 'В корзину', 'en' => 'Add to cart', 'cs' => 'Do košíku', 'ro' => 'Adaugă în coș', 'hu' => 'Kosárba' );
	return isset( $texts[ $lang ] ) ? $texts[ $lang ] : $texts['uk'];
}, 20 );

/* Вигляд на сторінках гібридів: «Додати в кошик» — головна кнопка, «Купити в 1 клік» — поруч, світла */
add_action( 'wp_head', function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return;
	}
	echo '<style id="mais-cart-css">
.mais-landing .summary form.cart{display:flex!important;flex-wrap:wrap;align-items:center;gap:10px}
.mais-landing .summary form.cart .quantity{margin:0!important}
.mais-landing .summary form.cart .quantity .qty{width:72px;height:50px;border:2px solid #0b3b29;border-radius:14px;font:800 20px/1 "Mais Montserrat",Montserrat,Arial,sans-serif;text-align:center;color:#0b3b29}
.mais-landing .mais-qty-unit{font-size:13px;line-height:1.2;color:#555;margin-right:4px}
.mais-landing .mais-qty-unit small{font-size:11px;color:#888}
.mais-landing .summary .single_add_to_cart_button{background:#0b3b29!important;color:#fff!important;border:0!important;border-radius:30px!important;padding:14px 28px!important;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-transform:none!important}
.mais-landing .summary .single_add_to_cart_button:hover{background:#145c41!important}
.mais-landing .summary form.cart .awooc-custom-order{background:#fff!important;color:#0b3b29!important;box-shadow:inset 0 0 0 2px #0b3b29!important;font-size:17px!important;padding:12px 22px!important}
.mais-landing .summary form.cart .awooc-custom-order:before{display:none}
</style>';
} );
