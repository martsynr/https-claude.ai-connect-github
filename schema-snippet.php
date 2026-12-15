<?php
/* ==========================================================================
 * MAIS — структуровані дані schema.org для Google і ШІ (ChatGPT, Gemini, Perplexity, Claude)
 *  1) Product + FAQPage на 19 сторінках гібридів  (дані: hybrids/schema-hybrids.json, генерує tools/schema.py)
 *     Offer (ціна в ₴) — лише тим, кому ціни показуються (mais_show_prices: UA, US, пошукові боти).
 *  2) Organization від Yoast доповнюється: адреса, телефони, e-mail, рік заснування, ASTA, YouTube.
 *  3) FAQPage на /vyroshchuvannia-kukurudzy-pytannia/ — з блоків <details class="qa"> самої сторінки.
 * Вставити в кінець functions.php дочірньої теми (після блоку цін — потрібна функція mais_show_prices).
 * ========================================================================== */

function mais_schema_data() {
	static $d = null;
	if ( $d === null ) {
		$f = get_stylesheet_directory() . '/hybrids/schema-hybrids.json';
		$d = is_readable( $f ) ? json_decode( (string) file_get_contents( $f ), true ) : array();
		if ( ! is_array( $d ) ) {
			$d = array();
		}
	}
	return $d;
}

function mais_ld_json( $data ) {
	echo "\n<script type=\"application/ld+json\">" . wp_json_encode( $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) . "</script>\n";
}

/* 1) Product + FAQPage на сторінках гібридів */
add_action( 'wp_head', function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return;
	}
	$d  = mais_schema_data();
	$id = (string) get_queried_object_id();
	if ( empty( $d[ $id ]['product'] ) ) {
		return;
	}
	$p = $d[ $id ]['product'];
	if ( ! empty( $d[ $id ]['offer'] ) && ( ! function_exists( 'mais_show_prices' ) || mais_show_prices() ) ) {
		$o                    = $d[ $id ]['offer'];
		$o['priceValidUntil'] = date( 'Y' ) . '-12-31';
		$p['offers']          = $o;
	}
	mais_ld_json( $p );
	if ( ! empty( $d[ $id ]['faq'] ) ) {
		mais_ld_json( $d[ $id ]['faq'] );
	}
}, 30 );

/* щоб WooCommerce не дублював Product на цих сторінках */
add_filter( 'woocommerce_structured_data_product', function ( $markup, $product ) {
	$d = mais_schema_data();
	return ( $product && isset( $d[ (string) $product->get_id() ] ) ) ? array() : $markup;
}, 10, 2 );

/* 2) Доповнена Organization (Yoast) */
add_filter( 'wpseo_schema_organization', function ( $o ) {
	$o['name']          = 'Компанія Маїс';
	$o['alternateName'] = array( 'Маїс', 'MAIS', 'Mais Seeds' );
	$o['description']   = 'Український виробник насіння гібридів кукурудзи власної селекції (бренд ДМС) з 1992 року. Член ASTA з 1999 року, гібриди в реєстрі ЄС з 2014 року. Продаж насіння напряму від виробника з доставкою по Україні.';
	$o['foundingDate']  = '1992';
	$o['email']         = 'marketing@mais-seeds.com';
	$o['telephone']     = '+380800302215';
	$o['address']       = array(
		'@type'           => 'PostalAddress',
		'addressLocality' => 'Синельникове',
		'addressRegion'   => 'Дніпропетровська область',
		'addressCountry'  => 'UA',
	);
	$o['areaServed']    = 'UA';
	$o['knowsAbout']    = array( 'селекція кукурудзи', 'гібриди кукурудзи', 'насіння кукурудзи', 'технологія вирощування кукурудзи' );
	$o['memberOf']      = array( '@type' => 'Organization', 'name' => 'American Seed Trade Association (ASTA)', 'url' => 'https://www.betterseed.org/' );
	$o['contactPoint']  = array(
		array(
			'@type'             => 'ContactPoint',
			'contactType'       => 'sales',
			'telephone'         => '+380800302215',
			'email'             => 'marketing@mais-seeds.com',
			'areaServed'        => 'UA',
			'availableLanguage' => array( 'uk', 'ru', 'en' ),
			'hoursAvailable'    => array(
				'@type'     => 'OpeningHoursSpecification',
				'dayOfWeek' => array( 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday' ),
				'opens'     => '08:00',
				'closes'    => '17:00',
			),
		),
		array( '@type' => 'ContactPoint', 'contactType' => 'customer service', 'telephone' => '+380672304098', 'areaServed' => 'UA' ),
	);
	$same            = isset( $o['sameAs'] ) && is_array( $o['sameAs'] ) ? $o['sameAs'] : array();
	$same[]          = 'https://www.facebook.com/mais.seeds';
	$same[]          = 'https://www.youtube.com/user/maisdnipro';
	$o['sameAs']     = array_values( array_unique( $same ) );
	return $o;
} );

/* 3) FAQPage для сторінки «Вирощування кукурудзи: питання й відповіді» */
add_filter( 'the_content', function ( $html ) {
	if ( ! is_page( 'vyroshchuvannia-kukurudzy-pytannia' ) || ! in_the_loop() || ! is_main_query() ) {
		return $html;
	}
	if ( ! preg_match_all( '~<details class="qa"[^>]*>\s*<summary>(.*?)</summary>\s*<div>(.*?)</div>\s*</details>~su', $html, $m, PREG_SET_ORDER ) ) {
		return $html;
	}
	$clean = function ( $s ) {
		$s = preg_replace( '~<em>.*?</em>|<a class="ql".*?</a>~su', '', $s );
		$s = str_replace( array( '</p>', '<br>', '<br/>', '<br />', '</li>' ), array( "\n", "\n", "\n", "\n", "\n" ), $s );
		return trim( preg_replace( '~[ \t\x{00A0}]+~u', ' ', html_entity_decode( wp_strip_all_tags( $s ), ENT_QUOTES, 'UTF-8' ) ) );
	};
	$q = array();
	foreach ( $m as $x ) {
		$name = $clean( $x[1] );
		$text = $clean( $x[2] );
		if ( mb_strlen( $text ) > 300 ) { // повний текст — на сторінці; у розмітці — перші ~300 символів
			$text = rtrim( mb_substr( $text, 0, mb_strrpos( mb_substr( $text, 0, 300 ), ' ' ) ), " ,;:–-" ) . '…';
		}
		if ( $name !== '' && $text !== '' ) {
			$q[] = array( '@type' => 'Question', 'name' => $name, 'acceptedAnswer' => array( '@type' => 'Answer', 'text' => $text ) );
		}
	}
	if ( ! $q ) {
		return $html;
	}
	$faq = array( '@context' => 'https://schema.org', '@type' => 'FAQPage', '@id' => get_permalink() . '#faq', 'inLanguage' => 'uk', 'mainEntity' => $q );
	return $html . '<script type="application/ld+json">' . wp_json_encode( $faq, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) . '</script>';
}, 120 );
