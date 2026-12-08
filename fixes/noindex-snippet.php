<?php
/**
 * SEO: noindex + виключення з карти сайту Yoast для службових сторінок WooCommerce
 * (кошик, оформлення, кабінет, магазин та їх копії) і кількох окремих сторінок.
 */
function mais_seo_noindex_ids() {
	return array(
		11513, // Kukorica DMS Praim (угорська сторінка)
		4191,  // HTML-мапа сайту
	);
}

function mais_is_system_page( $post ) {
	$slug = urldecode( $post->post_name );
	return (bool) preg_match( '/^(cart|checkout|my-account|shop)(-\d+)?$/', $slug )
		|| in_array( $slug, array( 'мій-кошик', 'моє-оформлення' ), true );
}

function mais_should_noindex( $post_id ) {
	$post = get_post( $post_id );
	if ( ! $post || 'page' !== $post->post_type ) {
		return false;
	}
	return in_array( (int) $post_id, mais_seo_noindex_ids(), true ) || mais_is_system_page( $post );
}

add_filter( 'wpseo_robots', function ( $robots ) {
	if ( is_page() && mais_should_noindex( get_queried_object_id() ) ) {
		return 'noindex, follow';
	}
	return $robots;
} );

add_filter( 'wpseo_exclude_from_sitemap_by_post_ids', function ( $ids ) {
	$pages = get_posts( array(
		'post_type'   => 'page',
		'post_status' => 'publish',
		'numberposts' => -1,
		'fields'      => 'ids',
		'lang'        => '',
	) );
	foreach ( $pages as $id ) {
		if ( mais_should_noindex( $id ) ) {
			$ids[] = $id;
		}
	}
	return array_values( array_unique( array_merge( (array) $ids, mais_seo_noindex_ids() ) ) );
} );
