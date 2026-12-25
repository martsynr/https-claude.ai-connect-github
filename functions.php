<?php
// Exit if accessed directly
if ( !defined( 'ABSPATH' ) ) exit;

// BEGIN ENQUEUE PARENT ACTION
// AUTO GENERATED - Do not modify or remove comment markers above or below:

if ( !function_exists( 'chld_thm_cfg_locale_css' ) ):
    function chld_thm_cfg_locale_css( $uri ){
        if ( empty( $uri ) && is_rtl() && file_exists( get_template_directory() . '/rtl.css' ) )
            $uri = get_template_directory_uri() . '/rtl.css';
        return $uri;
    }
endif;
add_filter( 'locale_stylesheet_uri', 'chld_thm_cfg_locale_css' );

// END ENQUEUE PARENT ACTION



//-----------------------

/*
 * Add widgets
 */
register_sidebar( array(
        'name' => __( 'Phones Top' ),
        'id' => 'top-area',
        'description' => __( 'All phones' ),
        'before_widget' => '',
        'after_widget' => '',
        'before_title' => '<h3>',
        'after_title' => '</h3>',
) );
register_sidebar( array(
        'name' => __( 'CallBack Form' ),
        'id' => 'callback-form',
        'description' => __( 'Data' ),
        'before_widget' => '',
        'after_widget' => '',
        'before_title' => '<h3>',
        'after_title' => '</h3>',
) );

/*
 * Themes .css
 */
function new_style_load() {
	$theme_uri = get_template_directory_uri();
	wp_register_style('new_style', $theme_uri.'/style.css');
	wp_enqueue_style('new_style');
}
add_action('wp_enqueue_scripts', 'new_style_load');


/*
 * We display the child pages on the parent page
 * shortcode: [devise_childpages]
 * php-code in the templates: <?php devise_list_child_pages(); ?>
 */
function devise_list_child_pages() {
	global $post;
	$string = ''; // PHP 8: змінна має бути визначена, навіть якщо дочірніх сторінок немає

	//if ( is_page() && $post->post_parent )
	//	$childpages = wp_list_pages( 'sort_column=menu_order&title_li=&child_of=' . $post->post_parent . '&echo=0' );
	//else
		$childpages = wp_list_pages( 'sort_column=menu_order&title_li=&child_of=' . $post->ID . '&echo=0' );

	if ( $childpages ) {
		$string = '<ul>' . $childpages . '</ul>';
	}
	return $string;
}
add_shortcode('devise_childpages', 'devise_list_child_pages');



// колонка "ID" в админке http://dimox.name/adding-id-column-to-wordpress-admin-area/
add_action('admin_init', 'admin_area_ID');
function admin_area_ID() {
  // для таксономий (рубрик, меток и т.д.)
  foreach (get_taxonomies() as $taxonomy) {
    add_action("manage_edit-{$taxonomy}_columns", 'tax_add_col');
    add_filter("manage_edit-{$taxonomy}_sortable_columns", 'tax_add_col');
    add_filter("manage_{$taxonomy}_custom_column", 'tax_show_id', 10, 3);
  }
  add_action('admin_print_styles-edit-tags.php', 'tax_id_style');
  function tax_add_col($columns) {return $columns + array ('tax_id' => 'ID');}
  function tax_show_id($v, $name, $id) {return 'tax_id' === $name ? $id : $v;}
  function tax_id_style() {print '<style>#tax_id{width:4em}</style>';}
  // для постов и страниц
  add_filter('manage_posts_columns', 'posts_add_col', 5);
  add_action('manage_posts_custom_column', 'posts_show_id', 5, 2);
  add_filter('manage_pages_columns', 'posts_add_col', 5);
  add_action('manage_pages_custom_column', 'posts_show_id', 5, 2);
  add_action('admin_print_styles-edit.php', 'posts_id_style');
  function posts_add_col($defaults) {$defaults['wps_post_id'] = __('ID'); return $defaults;}
  function posts_show_id($column_name, $id) {if ($column_name === 'wps_post_id') echo $id;}
  function posts_id_style() {print '<style>#wps_post_id{width:4em}</style>';}
}



// Delete <link rel="la-bu-da"...
remove_action ( 'wp_head', 'wp_shortlink_wp_head', 10,0 );
remove_action('wp_head','adjacent_posts_rel_link_wp_head');
remove_action('wp_head','feed_links_extra', 3);

// отключает иконки emoji
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'admin_print_scripts', 'print_emoji_detection_script' );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
remove_action( 'admin_print_styles', 'print_emoji_styles' );
remove_filter( 'the_content_feed', 'wp_staticize_emoji' );
remove_filter( 'comment_text_rss', 'wp_staticize_emoji' );
remove_filter( 'wp_mail', 'wp_staticize_emoji_for_email' );
//----- end --



// Отключение rss ленты
function fb_disable_feed() {
    wp_redirect(get_option('siteurl'));
}

add_action('do_feed', 'fb_disable_feed', 1);
add_action('do_feed_rdf', 'fb_disable_feed', 1);
add_action('do_feed_rss', 'fb_disable_feed', 1);
add_action('do_feed_rss2', 'fb_disable_feed', 1);
add_action('do_feed_atom', 'fb_disable_feed', 1);

remove_action( 'wp_head', 'feed_links_extra', 3 );
remove_action( 'wp_head', 'feed_links', 2 );
remove_action( 'wp_head', 'rsd_link' );
remove_action( 'wp_head', 'wlwmanifest_link' );
//----- end --



// --- Произвольные поля: Цена
function get_my_custom_field_price() {
    global $post;
	$price = get_post_meta($post->ID, "price_product", true);
    return ( empty($price) ? '' : '<div class="block_btn price_product">Цена: <span>'.$price.' грн.</span><div class="piece_product">1 мешок (80 000 семян)</div></div>' );
}
add_shortcode('price_product', 'get_my_custom_field_price');

// --- Шорткод кнопки "Купить в 1 клик"
function true_btn_pay( $atts, $shortcode_content = null ) {
	$params = shortcode_atts( array(
		'title' => 'Вы можете купить семена гибрида сделав быстрый заказ:'
	), $atts );

	return "<div class=\"in_this\">
		{$params['title']}" . do_shortcode($shortcode_content) . "
		" . do_shortcode('[price_product]') . "
		<div class=\"block_btn\">
			<a class=\"kad-btn btn-shortcode kad-btn-primary quickorder fancybox-inline\" href=\"#quickorder\">КУПИТЬ В 1 КЛИК<i class=\"icon-cart4\"></i></a>
		</div>
		<div class=\"row help\">
			<div class=\"separ\"></div>
			<div class=\"col-sm-3\">
				<img src=\"/wp-content/uploads/free-consult.png\" alt=\"Бесплатные консультации\" />
			</div>
			<div class=\"col-sm-9 text-left\">Нужна бесплатная консультация?<br />Звони:<ul><li><i class=\"icon-mobile\"></i> <a href=\"tel:0800302215\">0(800) 30-22-15</a> (все звонки на территории Украины бесплатны)</li><li><i class=\"icon-phone\"></i> <a href=\"tel:0566322215\">(05663) 2-22-15</a></li><li><i class=\"icon-clock\"></i> Пн&ndash;Пт: 8:00&ndash;17:00</li></ul></div>
		</div>
	</div>";
}
add_shortcode( 'btn_pay', 'true_btn_pay' );


// --- CF7: закрыть всплывающее окно после отправки формы 4075
// (старые вызовы ga() и Яндекс.Метрики убраны: этих счётчиков на сайте нет, вызов ломал скрипт)
add_action( 'wp_footer', 'mycustom_wp_footer' );
function mycustom_wp_footer() {
?>
<script type="text/javascript">
document.addEventListener( 'wpcf7mailsent', function( event ) {
    if ( '4075' == event.detail.contactFormId ) {
        setTimeout(function(){ if (window.jQuery && jQuery.fancybox) { jQuery.fancybox.close(); } }, 1500);
    }
}, false );
</script>
<?php
}



/*
 * noindex для служебных параметров
 */
function wph_noindex_follow() {
    if(isset($_GET['gibrid']) || isset($_GET['from'])) {
        echo '<meta name="robots" content="noindex, follow" />'.PHP_EOL;
    }
}
add_action('wp_head', 'wph_noindex_follow');



/*
 * Гео-редирект: відвідувачі з Польщі одразу йдуть на kozackakukurydza.pl (302 — тимчасовий, правильний для гео).
 * Пошукові та інші боти не перенаправляються (інакше Google не проіндексує сайт).
 * Тест: ?geo_test=PL (має перекинути), ?geo_test=UA (лишає на сайті).
 * + редирект ?gibrid
 */
define( 'MAIS_PL_TARGET', 'https://www.kozackakukurydza.pl/' );
function true_301_redirect() {
	$ua  = isset( $_SERVER['HTTP_USER_AGENT'] ) ? $_SERVER['HTTP_USER_AGENT'] : '';
	$bot = (bool) preg_match( '/bot|crawl|spider|slurp|facebookexternalhit|embedly|preview|lighthouse|pagespeed/i', $ua );
	if ( ! $bot && ! is_admin() && mais_visitor_country() === 'PL' ) {
		nocache_headers();
		header( 'Vary: *' );
		wp_redirect( MAIS_PL_TARGET, 302, 'mais-geo' );
		exit;
	}

	/* https://misha.blog/wordpress/kak-izmenit-url-functions-php.html */
	if ( isset( $_GET['gibrid'] ) ) {
		wp_redirect( site_url( '/katalog-gibridov-kukuruzy/' ), 301 );
		exit();
	}
}
add_action( 'template_redirect', 'true_301_redirect', 1 );

/* HTML не кешується в браузері на 10 днів (інакше поляк, що вже бував на сайті, не потрапить на редирект,
 * а зміни на сайті доходять із запізненням). Картинки, CSS і JS кешуються, як і раніше. */
add_action( 'send_headers', function () {
	if ( ! is_admin() ) {
		header( 'Cache-Control: no-cache, must-revalidate, max-age=0' );
	}
} );



/*
 * "Хлебные крошки" для WordPress
 * автор: Dimox http://dimox.name/wordpress-breadcrumbs-without-a-plugin/
 * версия: 2019.03.03
 * лицензия: MIT
*/
function dimox_breadcrumbs() {

  /* === ОПЦИИ (тексты на языке текущей страницы Polylang) === */
  $lang = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
  $i18n = array(
    'uk' => array( 'Головна', 'Результати пошуку за запитом "%s"', 'Записи з тегом "%s"', 'Статті автора %s', 'Помилка 404', 'Сторінка %s', 'Сторінка коментарів %s' ),
    'ru' => array( 'Главная', 'Результаты поиска по запросу "%s"', 'Записи с тегом "%s"', 'Статьи автора %s', 'Ошибка 404', 'Страница %s', 'Страница комментариев %s' ),
    'en' => array( 'Home', 'Search results for "%s"', 'Posts tagged "%s"', 'Articles by %s', 'Error 404', 'Page %s', 'Comments page %s' ),
    'cs' => array( 'Domů', 'Výsledky hledání pro "%s"', 'Příspěvky se štítkem "%s"', 'Články autora %s', 'Chyba 404', 'Stránka %s', 'Stránka komentářů %s' ),
  );
  $tr = isset( $i18n[ $lang ] ) ? $i18n[ $lang ] : $i18n['uk'];
  $text['home']     = $tr[0]; // текст ссылки "Главная"
  $text['category'] = '%s'; // текст для страницы рубрики
  $text['search']   = $tr[1]; // текст для страницы с результатами поиска
  $text['tag']      = $tr[2]; // текст для страницы тега
  $text['author']   = $tr[3]; // текст для страницы автора
  $text['404']      = $tr[4]; // текст для страницы 404
  $text['page']     = $tr[5]; // текст 'Страница N'
  $text['cpage']    = $tr[6]; // текст 'Страница комментариев N'

  $wrap_before    = '<div class="breadcrumbs" itemscope itemtype="https://schema.org/BreadcrumbList">'; // открывающий тег обертки
  $wrap_after     = '</div><!-- .breadcrumbs -->'; // закрывающий тег обертки
  $sep            = '<span class="breadcrumbs__separator"> › </span>'; // разделитель между "крошками"
  $before         = '<span class="breadcrumbs__current">'; // тег перед текущей "крошкой"
  $after          = '</span>'; // тег после текущей "крошки"

  $show_on_home   = 0; // 1 - показывать "хлебные крошки" на главной странице, 0 - не показывать
  $show_home_link = 1; // 1 - показывать ссылку "Главная", 0 - не показывать
  $show_current   = 1; // 1 - показывать название текущей страницы, 0 - не показывать
  $show_last_sep  = 1; // 1 - показывать последний разделитель, когда название текущей страницы не отображается, 0 - не показывать
  /* === КОНЕЦ ОПЦИЙ === */

  global $post;
  $home_url       = function_exists( 'pll_home_url' ) ? pll_home_url() : home_url('/');
  $link           = '<span itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">';
  $link          .= '<a class="breadcrumbs__link" href="%1$s" itemprop="item"><span itemprop="name">%2$s</span></a>';
  $link          .= '<meta itemprop="position" content="%3$s" />';
  $link          .= '</span>';
  $parent_id      = ( $post ) ? $post->post_parent : '';
  $home_link      = sprintf( $link, $home_url, $text['home'], 1 );

  if ( is_home() || is_front_page() ) {

    if ( $show_on_home ) echo $wrap_before . $home_link . $wrap_after;

  } else {

    $position = 0;

    echo $wrap_before;

    if ( $show_home_link ) {
      $position += 1;
      echo $home_link;
    }

    if ( is_category() ) {
      $parents = get_ancestors( get_query_var('cat'), 'category' );
      foreach ( array_reverse( $parents ) as $cat ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
      }
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        $cat = get_query_var('cat');
        echo $sep . sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_current ) {
          if ( $position >= 1 ) echo $sep;
          echo $before . sprintf( $text['category'], single_cat_title( '', false ) ) . $after;
        } elseif ( $show_last_sep ) echo $sep;
      }

    } elseif ( is_search() ) {
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        if ( $show_home_link ) echo $sep;
        echo sprintf( $link, $home_url . '?s=' . get_search_query(), sprintf( $text['search'], get_search_query() ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_current ) {
          if ( $position >= 1 ) echo $sep;
          echo $before . sprintf( $text['search'], get_search_query() ) . $after;
        } elseif ( $show_last_sep ) echo $sep;
      }

    } elseif ( is_year() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . get_the_time('Y') . $after;
      elseif ( $show_home_link && $show_last_sep ) echo $sep;

    } elseif ( is_month() ) {
      if ( $show_home_link ) echo $sep;
      $position += 1;
      echo sprintf( $link, get_year_link( get_the_time('Y') ), get_the_time('Y'), $position );
      if ( $show_current ) echo $sep . $before . get_the_time('F') . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_day() ) {
      if ( $show_home_link ) echo $sep;
      $position += 1;
      echo sprintf( $link, get_year_link( get_the_time('Y') ), get_the_time('Y'), $position ) . $sep;
      $position += 1;
      echo sprintf( $link, get_month_link( get_the_time('Y'), get_the_time('m') ), get_the_time('F'), $position );
      if ( $show_current ) echo $sep . $before . get_the_time('d') . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_single() && ! is_attachment() ) {
      if ( get_post_type() != 'post' ) {
        $position += 1;
        $post_type = get_post_type_object( get_post_type() );
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_post_type_archive_link( $post_type->name ), $post_type->labels->name, $position );
        if ( $show_current ) echo $sep . $before . get_the_title() . $after;
        elseif ( $show_last_sep ) echo $sep;
      } else {
        $cat = get_the_category(); $catID = $cat[0]->cat_ID;
        $parents = get_ancestors( $catID, 'category' );
        $parents = array_reverse( $parents );
        $parents[] = $catID;
        foreach ( $parents as $cat ) {
          $position += 1;
          if ( $position > 1 ) echo $sep;
          echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
        }
        if ( get_query_var( 'cpage' ) ) {
          $position += 1;
          echo $sep . sprintf( $link, get_permalink(), get_the_title(), $position );
          echo $sep . $before . sprintf( $text['cpage'], get_query_var( 'cpage' ) ) . $after;
        } else {
          if ( $show_current ) echo $sep . $before . get_the_title() . $after;
          elseif ( $show_last_sep ) echo $sep;
        }
      }

    } elseif ( is_post_type_archive() ) {
      $post_type = get_post_type_object( get_post_type() );
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_post_type_archive_link( $post_type->name ), $post_type->label, $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . $post_type->label . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_attachment() ) {
      $parent = get_post( $parent_id );
      $cat = get_the_category( $parent->ID ); $catID = $cat[0]->cat_ID;
      $parents = get_ancestors( $catID, 'category' );
      $parents = array_reverse( $parents );
      $parents[] = $catID;
      foreach ( $parents as $cat ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
      }
      $position += 1;
      echo $sep . sprintf( $link, get_permalink( $parent ), $parent->post_title, $position );
      if ( $show_current ) echo $sep . $before . get_the_title() . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_page() && ! $parent_id ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . get_the_title() . $after;
      elseif ( $show_home_link && $show_last_sep ) echo $sep;

    } elseif ( is_page() && $parent_id ) {
      $parents = get_post_ancestors( get_the_ID() );
      foreach ( array_reverse( $parents ) as $pageID ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_page_link( $pageID ), get_the_title( $pageID ), $position );
      }
      if ( $show_current ) echo $sep . $before . get_the_title() . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_tag() ) {
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        $tagID = get_query_var( 'tag_id' );
        echo $sep . sprintf( $link, get_tag_link( $tagID ), single_tag_title( '', false ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . sprintf( $text['tag'], single_tag_title( '', false ) ) . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_author() ) {
      $author = get_userdata( get_query_var( 'author' ) );
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        echo $sep . sprintf( $link, get_author_posts_url( $author->ID ), sprintf( $text['author'], $author->display_name ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . sprintf( $text['author'], $author->display_name ) . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_404() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . $text['404'] . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( has_post_format() && ! is_singular() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      echo get_post_format_string( get_post_format() );
    }

    echo $wrap_after;

  }
} // end of dimox_breadcrumbs()



/*
 * Одиниці після ціни: "/1 мішок"
 * (раніше тут викликалась застаріла woocommerce_price(), результат якої все одно не використовувався)
 */
add_filter( 'woocommerce_get_price_html', 'wc_custom_price', 10, 2 );
function wc_custom_price( $price, $product ) {
  if ( function_exists( 'pll_current_language' ) && 'ru' === pll_current_language() )
    return $price . '/1 мешок';
  return $price . '/1 мішок';
}



//Как заменить символ гривны
add_filter( 'woocommerce_currencies', 'add_my_currency' );
function add_my_currency( $currencies ) {
     $currencies['UAH'] = __( 'Українська гривня', 'woocommerce' );
     return $currencies;
}
add_filter('woocommerce_currency_symbol', 'add_my_currency_symbol', 10, 2);
function add_my_currency_symbol( $currency_symbol, $currency ) {
     switch( $currency ) {
         case 'UAH': $currency_symbol = 'грн.'; break;
     }
     return $currency_symbol;
}




// Хлебные крошки в Woocommerce
function woocommerce_breadcrumb( $args = array() ) {
  $args = wp_parse_args( $args, apply_filters( 'woocommerce_breadcrumb_defaults', array(
    'delimiter'   => ' / ',
    'wrap_before' => '',
    'wrap_after'  => '',
    'before'      => '',
    'after'       => '',
    'home'        => _x( 'Home', 'breadcrumb', 'woocommerce' ),
  ) ) );

  $breadcrumbs = new WC_Breadcrumb();

  if ( ! empty( $args['home'] ) ) {
    $breadcrumbs->add_crumb( $args['home'], apply_filters( 'woocommerce_breadcrumb_home_url', home_url() ) );
  }

  $args['breadcrumb'] = $breadcrumbs->generate();

  /**
   * @hooked WC_Structured_Data::generate_breadcrumblist_data() - 10
   */
  do_action( 'woocommerce_breadcrumb', $breadcrumbs, $args );

  wc_get_template( 'global/breadcrumb.php', $args );
}



// добавим наш текст в тайтл только для товаров
add_filter('pre_get_document_title', 'change_the_product_title');
function change_the_product_title( $title = '' ) {
    if ( ! function_exists( 'is_product' ) || ! is_product() ) {
        return $title; // PHP 8: для остальных страниц возвращаем как было
    }
    $name = single_post_title( '', false );
    $my_lang = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
    if ( $my_lang == 'ru' )
      $title = 'Купить ' . $name . ' - семена кукурузы ураинского производителя МАИС Днепр';
    else
      $title = 'Купити ' . $name . ' - насіння кукурудзи від українського виробника МАИС Дніпро';
    return $title;
}



/* Мета-поля для категорий товаров */
// https://seo-mayak.com/sozdanie-bloga/plaginy-wordpress/title-description-keywords-i-h1-dlya-kategorij-tovarov-woocommerce.html
add_action("product_cat_edit_form_fields", 'mayak_meta_product_cat');
function mayak_meta_product_cat($term){
    ?>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Заголовок (title)</label></th>
            <td>
                <input type="text" name="mayak[title]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'title', 1 ) ) ?>"><br />
                <p class="description">Не более 60 знаков, включая пробелы</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Краткое описание (description)</label></th>
            <td>
                <input type="text" name="mayak[description]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'description', 1 ) ) ?>"><br />
                <p class="description">Краткое описание (description)</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Заголовок h1</label></th>
            <td>
                <input type="text" name="mayak[h1]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'h1', 1 ) ) ?>"><br />
                <p class="description">Заголовок страницы</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Ключевые слова</label></th>
            <td>
                <input type="text" name="mayak[keywords]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'keywords', 1 ) ) ?>"><br />
                <p class="description">Ключевые слова (keywords)</p>
            </td>
        </tr>
    <?php
}
/* Сохранение данных в БД */
add_action('edited_product_cat', 'mayak_save_meta_product_cat');
add_action('create_product_cat', 'mayak_save_meta_product_cat');
function mayak_save_meta_product_cat($term_id){
    if (!isset($_POST['mayak']) || !is_array($_POST['mayak']))
        return;
    $mayak = array_map('trim', $_POST['mayak']);
    foreach($mayak as $key => $value){
        if(empty($value)){
            delete_term_meta($term_id, $key);
            continue;
        }
        update_term_meta($term_id, $key, $value);
    }
    return $term_id;
}
/* Вывод title для категорий товаров */
add_filter('single_term_title', 'mayak_filter_single_cat_title', 10, 1);
add_filter( 'single_term_title', 'mayak_poduct_cat_title', 10, 1);
function mayak_filter_single_cat_title( $title = '' ) {
    $obj = get_queried_object();
    if ( ! $obj || empty( $obj->term_id ) ) {
        return $title;
    }
    return get_term_meta ($obj->term_id, 'title', true);
}
function mayak_poduct_cat_title($pct){
    if(empty($pct)){
        $obj = get_queried_object();
        $pct = ( $obj && isset( $obj->name ) ) ? $obj->name : '';
    }
    return $pct;
}
/* Заголовок h1 для категорий товаров Woocommerce */
if ( isset( $_SERVER['REQUEST_URI'] ) && false !== strpos( $_SERVER['REQUEST_URI'], '/product-category/' ) )
add_filter ( 'virtue_woocommerce_page_title_left' , 'mayak_woocommerce_product_cat_h1' , 10 , 2 );
function mayak_product_cat_h1(){
    $pch = get_term_meta (get_queried_object()->term_id, 'h1', true);
    if(empty($pch)){
       echo '<h1 class="woocommerce-products-header__title page-title">'.get_queried_object()->name.'</h1>';
    }
    else
    	echo '<h1 class="woocommerce-products-header__title page-title">'.$pch.'</h1>';
}
function mayak_woocommerce_product_cat_h1(){
    return  mayak_product_cat_h1();
}
/* Вывод description для категорий товаров */
add_action('wp_head', 'mayak_description_product_cat', 1, 1);
function mayak_description_product_cat(){
    if(is_product_category()){
    $pcd = get_term_meta (get_queried_object()->term_id, 'description', true);
    if(!empty($pcd)){
    $meta = '<meta name="description"  content="'.esc_attr($pcd).'"/>'."\n";
    }
    else {
       $pcd = wp_filter_nohtml_kses(mb_substr(category_description(), 0, 280));
       $meta = '<meta name="description"  content="'.esc_attr($pcd).'"/>'."\n";
    }
    echo $meta;
    }
}


// Заменяем стоимость нулевой цены словом
add_filter( 'woocommerce_get_price_html', 'product_price_free_zero_empty', 100, 2 );
function product_price_free_zero_empty( $price, $product ){
	if ( '' === $product->get_price() || 0 == $product->get_price() ) {
	    $price = '<span class="woocommerce-Price-amount amount">Дізнайтеся ціну</span>';
	}
	return $price;
}


// Товары, которых нет в наличии, в WooCommerce показывать в конце списка
class iWC_Orderby_Stock_Status {
public function __construct() {
    if (in_array('woocommerce/woocommerce.php', apply_filters('active_plugins', get_option('active_plugins')))) {
        add_filter('posts_clauses', array($this, 'order_by_stock_status'), 2000);
    }
}
public function order_by_stock_status($posts_clauses) {
    global $wpdb;
    if (is_woocommerce() && (is_shop() || is_product_category() || is_product_tag())) {
        $posts_clauses['join'] .= " INNER JOIN $wpdb->postmeta istockstatus ON ($wpdb->posts.ID = istockstatus.post_id) ";
        $posts_clauses['orderby'] = " istockstatus.meta_value ASC, " . $posts_clauses['orderby'];
        $posts_clauses['where'] = " AND istockstatus.meta_key = '_stock_status' AND istockstatus.meta_value <> '' " . $posts_clauses['where'];
    }
    return $posts_clauses;
    }
}
new iWC_Orderby_Stock_Status;


// надпись на кнопке "Добавить в корзину" -> "Купити" (на языке страницы)
add_filter( 'woocommerce_product_single_add_to_cart_text', 'woo_new_text_for_butt_cart' );
function woo_new_text_for_butt_cart() {
   $lang  = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
   $texts = array( 'uk' => 'Купити', 'ru' => 'Купить', 'en' => 'Buy', 'cs' => 'Koupit' );
   return isset( $texts[ $lang ] ) ? $texts[ $lang ] : $texts['uk'];
}


// изменить количество товаров на странице интернет магазина WooCommerce
// PHP 8: create_function() удалена, используем анонимную функцию
add_filter( 'loop_shop_per_page', function ( $cols ) { return 24; }, 20 );



// Woocommerce pagination - prevent 301 redirect on page 1
add_filter('paginate_links', function($link) {
    $pos = strpos($link, 'page/1');
    if($pos !== false) {
        $link = substr($link, 0, $pos);
    }
    return $link;
});

/* woocommerce custom */



// отключить обновления темы
function remove_theme_updates($value) {
  return null;
}
add_filter('site_transient_update_themes', 'remove_theme_updates');



/**
 * Замена ID выводимой формы для плагина Polylang
 *
 * @sourcecode    https://wpruse.ru/my-plugins/art-woocommerce-order-one-click/
 * @author        Artem Abramovich
 * @testedwith    WC 3.6
 *
 * @param int $selected_form_id ID формы из настроек
 *
 * @return int
 */
function awooc_change_form_id_to_polylang( $selected_form_id ) {

	if ( 'uk' === pll_current_language() ) {
		$form_id = (int) 9465; // ID формы
	} elseif ( 'ru' === pll_current_language() ) {
		$form_id = (int) 9156; // ID формы
	} else {
		$form_id = $selected_form_id;
	}

	return $form_id;
}
add_filter( 'awooc_selected_form_id', 'awooc_change_form_id_to_polylang' );



// Check if SSL
add_action('init', 'redirect_http_to_https');
function redirect_http_to_https(){
	if( is_ssl() ) return;
	if ( 0 === strpos($_SERVER['REQUEST_URI'], 'http') )
		wp_redirect( set_url_scheme( $_SERVER['REQUEST_URI'], 'https' ), 301 );
	else
		wp_redirect( 'https://' . $_SERVER['HTTP_HOST'] . $_SERVER['REQUEST_URI'], 301 );
	exit;
}


//
//
add_filter( 'use_widgets_block_editor', '__return_false' );





add_action( 'kadence_mobile_header_before_items', 'custom_add_mobile_lang' );
function custom_add_mobile_lang() {
	echo '<!-- outputs a list of languages names -->
	<ul class="lang-switcher">';
	pll_the_languages( array( 'dropdown' => 1 ) );
	echo '</ul>';
}

/**
 * SEO: noindex + виключення з карти сайту Yoast для службових сторінок WooCommerce
 * (кошик, оформлення, кабінет, магазин та їх копії) і кількох окремих сторінок.
 */
function mais_seo_noindex_ids() {
	return array(
		11513, // Kukorica DMS Praim (угорська сторінка)
		4191,  // HTML-мапа сайту
		10752, // Повна версія меню сайта
		10964, // Basket (кошик)
		11656, 11657, 11658, // cs: košík, pokladna, můj účet
		11997, // meet
		12391, // vrozhai (QR-сторінка)
		12388, // Врожайність гібридів кукурудзи (QR-сторінка)
		5168,  // День кукурудзи 2018
		9401,  // Кукурудза 2020
		11532, // Kukorica vetőmag (угорська)
		8522,  // Оплата и доставка (російською в українському розділі)
		5247,  // Компания МАИС приглашает на выставки (2018, російською)
		4316,  // Семена подсолнечника (російською в українському розділі)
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
		13014 => 'unity', // ДМС Юніті
		13024 => 'gildiia', // ДМС Гільдія
		13057 => 'domen', // ДМС Домен
		9031 => 'grono', // ДМС Гроно
		13059 => 'tristan', // ДМС Трістан
		13268 => 'traian', // ДМС Траян
		13269 => 'trafik', // ДМС Трафік
		13020 => 'tiudor', // ДМС Тюдор
		13016 => 'honor', // ДМС Гонор
		13285 => 'dms4011', // ДМС 4011
		13065 => 'oniks', // ДМС Онікс
		13279 => 'sapfir', // ДМС Сапфір
		13278 => 'taller', // ДМС Таллер
		13280 => 'krok', // ДМС Крок
		13281 => 'dms3111', // ДМС 3111
		13283 => 'forsazh', // ДМС Форсаж
		13284 => 'orlan', // ДМС Орлан
		12889 => 'hammer', // ДМС Хаммер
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
		echo '<a class="mais-call" href="tel:0800302215"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" style="vertical-align:-3px;margin-right:6px;fill:currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>0 800 30-22-15</a>'
			. '<span class="mais-call-note">безкоштовно по Україні</span>'
			. '<span class="mais-msg"><span class="mais-msg-t">Пишіть у месенджер<b>067 230 40 98</b></span><a class="mais-msg-a" style="background:#7360f2" href="viber://chat?number=%2B380672304098" target="_blank" rel="noopener" aria-label="Viber" title="Viber"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M11.4 0C9.473.028 5.333.344 3.02 2.467 1.302 4.187.696 6.7.633 9.817.57 12.933.488 18.776 6.12 20.36h.003l-.004 2.416s-.037.977.61 1.177c.777.242 1.234-.5 1.98-1.302.407-.44.972-1.084 1.397-1.58 3.85.326 6.812-.416 7.15-.525.776-.252 5.176-.816 5.892-6.657.74-6.02-.36-9.83-2.34-11.546-.596-.55-3.006-2.3-8.375-2.323 0 0-.395-.025-1.037-.017zm.058 1.693c.545-.004.88.017.88.017 4.542.02 6.717 1.388 7.222 1.846 1.675 1.435 2.53 4.868 1.906 9.897v.002c-.604 4.878-4.174 5.184-4.832 5.395-.28.09-2.882.737-6.153.524 0 0-2.436 2.94-3.197 3.704-.12.12-.26.167-.352.144-.13-.033-.166-.188-.165-.414l.02-4.018c-4.762-1.32-4.485-6.292-4.43-8.895.054-2.604.543-4.738 1.996-6.173 1.96-1.773 5.474-2.018 7.11-2.03zm.38 2.602c-.167 0-.303.135-.304.302 0 .167.133.303.3.305 1.624.01 2.946.537 4.028 1.592 1.073 1.046 1.62 2.468 1.633 4.334.002.167.14.3.307.3.166-.002.3-.138.3-.304-.014-1.984-.618-3.596-1.816-4.764-1.19-1.16-2.692-1.753-4.447-1.765zm-3.96.695c-.19-.032-.4.005-.616.117l-.01.002c-.43.247-.816.562-1.146.932-.002.004-.006.004-.008.008-.267.323-.42.638-.46.948-.008.046-.01.093-.007.14 0 .136.022.27.065.4l.013.01c.135.48.473 1.276 1.205 2.604.42.768.903 1.5 1.446 2.186.27.344.56.673.87.984l.132.132c.31.308.64.6.984.87.686.543 1.418 1.027 2.186 1.447 1.328.733 2.126 1.07 2.604 1.206l.01.014c.13.042.265.064.402.063.046.002.092 0 .138-.008.31-.036.627-.19.948-.46.004 0 .003-.002.008-.005.37-.33.683-.72.93-1.148l.003-.01c.225-.432.15-.842-.18-1.12-.004 0-.698-.58-1.037-.83-.36-.255-.73-.492-1.113-.71-.51-.285-1.032-.106-1.248.174l-.447.564c-.23.283-.657.246-.657.246-3.12-.796-3.955-3.955-3.955-3.955s-.037-.426.248-.656l.563-.448c.277-.215.456-.737.17-1.248-.217-.383-.454-.756-.71-1.115-.25-.34-.826-1.033-.83-1.035-.137-.165-.31-.265-.502-.297zm4.49.88c-.158.002-.29.124-.3.282-.01.167.115.312.282.324 1.16.085 2.017.466 2.645 1.15.63.688.93 1.524.906 2.57-.002.168.13.306.3.31.166.003.305-.13.31-.297.025-1.175-.334-2.193-1.067-2.994-.74-.81-1.777-1.253-3.05-1.346h-.024zm.463 1.63c-.16.002-.29.127-.3.287-.008.167.12.31.288.32.523.028.875.175 1.113.422.24.245.388.62.416 1.164.01.167.15.295.318.287.167-.008.295-.15.287-.317-.03-.644-.215-1.178-.58-1.557-.367-.378-.893-.574-1.52-.607h-.018z"/></svg></a><a class="mais-msg-a" style="background:#229ed9" href="https://t.me/+380672304098" target="_blank" rel="noopener" aria-label="Telegram" title="Telegram"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg></a><a class="mais-msg-a" style="background:#25d366" href="https://wa.me/380672304098" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg></a></span>';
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
.mais-landing .summary .awooc-custom-order:before{content:"";display:inline-block;width:24px;height:24px;margin:-4px 10px 0 0;vertical-align:middle;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22%3E%3Cpath d=%22M1 2.5h3.2l.8 3h16.3l-2.4 9.2H7.2l.5 2h11.6v2H6.2L2.7 4.5H1z%22/%3E%3Ccircle cx=%228.5%22 cy=%2221%22 r=%221.8%22/%3E%3Ccircle cx=%2217.5%22 cy=%2221%22 r=%221.8%22/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22%3E%3Cpath d=%22M1 2.5h3.2l.8 3h16.3l-2.4 9.2H7.2l.5 2h11.6v2H6.2L2.7 4.5H1z%22/%3E%3Ccircle cx=%228.5%22 cy=%2221%22 r=%221.8%22/%3E%3Ccircle cx=%2217.5%22 cy=%2221%22 r=%221.8%22/%3E%3C/svg%3E") center/contain no-repeat}
.mais-landing .mais-call{display:inline-block;background:#f2c200;color:#0b3b29!important;border-radius:30px;padding:12px 26px;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif;text-decoration:none!important}
.mais-landing .mais-call-note{font-size:13px;line-height:1.25;color:#555;max-width:85px}
.mais-landing .mais-msg{display:inline-flex;align-items:center;gap:10px;margin-left:auto}
.mais-landing .mais-msg-t{font-size:13px;line-height:1.25;color:#555;text-align:right}
.mais-landing .mais-msg-t b{display:block;color:#0b3b29;font:800 17px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif}
.mais-landing .mais-msg-a{display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:50%;transition:transform .15s}
.mais-landing .mais-msg-a:hover{transform:translateY(-2px)}
.mais-landing .mais-msg-a svg{width:24px;height:24px}
@media (max-width:640px){.mais-landing .mais-msg{margin-left:0;width:100%}.mais-landing .mais-msg-t{text-align:left;margin-right:auto}}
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
.blockMsgAwooc .awooc-popup-title:after{content:"Залиште номер — ми Вам передзвонимо, проконсультуємо і оформимо замовлення.";display:block;margin-top:10px;color:#e8f0ea;font:400 14px/1.45 Verdana,Arial,sans-serif;letter-spacing:0;text-transform:none}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:before{content:"Заказ семян"}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:after{content:"Оставьте номер — менеджер перезвонит, проконсультирует и оформит заказ."}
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

/* ============================================================
 * Сторінка цін /nasinnia-kukurudzy-tsina/: ціни в ₴ бачать лише
 * відвідувачі з дозволених країн (UA, US — щоб Google бачив ціни; MD, RO — прикордонні села),
 * а також перевірені пошукові роботи Google/Bing.
 * Решта бачить таблицю гібридів (назва, ФАО, посилання) без цін
 * і повідомлення «Ціни доступні для покупців в Україні…».
 * Тест: ?geo_test=CZ (без цін) або ?geo_test=UA (з цінами).
 * Вставити в functions.php дочірньої теми (без рядка <?php).
 * ============================================================ */

define( 'MAIS_PRICE_SLUG', 'nasinnia-kukurudzy-tsina' );
define( 'MAIS_PRICE_COUNTRIES', 'UA,US,MD,RO' ); // MD, RO — прикордонні села (Мамалига, Буковина, Одещина) ловлять мобільний зв'язок сусідів

function mais_visitor_country() {
	static $c = null;
	if ( $c !== null ) {
		return $c;
	}
	if ( isset( $_GET['geo_test'] ) && preg_match( '/^[A-Za-z]{2}$/', $_GET['geo_test'] ) ) {
		return $c = strtoupper( $_GET['geo_test'] );
	}
	$ip = isset( $_SERVER['HTTP_CF_CONNECTING_IP'] ) ? $_SERVER['HTTP_CF_CONNECTING_IP'] : ( isset( $_SERVER['REMOTE_ADDR'] ) ? $_SERVER['REMOTE_ADDR'] : '' );
	$c  = '';
	if ( $ip ) {
		if ( ! class_exists( 'SxGeo' ) ) {
			require_once get_stylesheet_directory() . '/sxgeo/SxGeo.php';
		}
		$g = new SxGeo( get_stylesheet_directory() . '/sxgeo/SxGeo.dat' );
		$c = (string) $g->getCountry( $ip );
		unset( $g );
	}
	return $c;
}

/* Справжній Googlebot/Bingbot: перевірка зворотним і прямим DNS. */
function mais_is_search_bot() {
	$ua = isset( $_SERVER['HTTP_USER_AGENT'] ) ? $_SERVER['HTTP_USER_AGENT'] : '';
	if ( ! preg_match( '/Googlebot|Google-InspectionTool|bingbot/i', $ua ) || isset( $_GET['geo_test'] ) ) {
		return false;
	}
	$ip   = isset( $_SERVER['REMOTE_ADDR'] ) ? $_SERVER['REMOTE_ADDR'] : '';
	$host = $ip ? gethostbyaddr( $ip ) : '';
	if ( ! $host || ! preg_match( '/\.(googlebot\.com|google\.com|search\.msn\.com)$/i', $host ) ) {
		return false;
	}
	return gethostbyname( $host ) === $ip;
}

function mais_show_prices() {
	$c = mais_visitor_country();
	if ( $c === '' ) {
		return true; // країну не визначено (напр. приватна IP) — показуємо
	}
	return in_array( $c, explode( ',', MAIS_PRICE_COUNTRIES ), true ) || mais_is_search_bot();
}

function mais_price_geo_filter( $html ) {
	if ( ! is_page( MAIS_PRICE_SLUG ) || strpos( $html, '₴' ) === false || mais_show_prices() ) {
		return $html;
	}
	$orig = $html;
	$tel  = '<a href="tel:0800302215">0 800 30 22 15</a>';
	$ask  = '<a class="mp-call" href="tel:0800302215" style="display:inline-block;background:#f2c200;color:#0b3b29;border-radius:20px;padding:4px 12px;font-weight:700;text-decoration:none;white-space:nowrap">за запитом</a>';
	// 1) нова таблиця: <span class="mp-p">3&nbsp;400&nbsp;₴</span>
	$html = preg_replace( '#<span class="mp-p">[^<]*</span>#u', $ask, $html );
	// 2) стара таблиця: <td class="mp-price …"><b>3 400</b> ₴</td>, атрибути data-f/y25/y24, фільтр «Ціна, ₴»
	$html = preg_replace( '#(<td class="mp-price[^"]*"[^>]*>)\s*<b>[^<]*</b>\s*₴\s*(</td>)#u', '$1' . $ask . '$2', (string) $html );
	$html = preg_replace( '#\sdata-(f|y25|y24)="[^"]+"#', ' data-$1="1"', (string) $html );
	$html = preg_replace( '#<div class="mp-fgroup" data-k="p">.*?</div></div>#su', '<div class="mp-fgroup" data-k="p" style="display:none"><div class="mp-chips"><button class="mp-chip" aria-pressed="true" data-v="all">Усі</button></div></div>', (string) $html );
	// 3) будь-які інші ненульові суми в ₴/грн у тексті сторінки («0 ₴ доставка» лишається)
	$sp   = '(?:\s|&nbsp;|&#160;|\x{00A0}|\x{202F})';
	$html = preg_replace( '~(?:від' . $sp . '+)?(?<![\d])[1-9][\d]*(?:' . $sp . '\d{3})*' . $sp . '?(?:₴|грн\.?)~u', 'ціна за запитом', (string) $html );
	// 4) повідомлення перед таблицею (нова розмітка .mp або стара #mais-price)
	$msg  = '<div style="margin:0 0 16px;padding:14px 18px;background:#f5f7f2;border-left:4px solid #f2c200;border-radius:8px"><b>Ціни доступні для покупців в Україні</b> — зателефонуйте ' . $tel . ' (безкоштовно по Україні).</div>';
	if ( strpos( (string) $html, '<div class="mp">' ) !== false ) {
		$html = preg_replace( '#<div class="mp">#', $msg . '<div class="mp">', (string) $html, 1 );
	} else {
		$html = preg_replace( '#(<div id="mais-price"[^>]*>)#', '$1' . $msg, (string) $html, 1 );
	}
	return $html ? $html : $orig; // якщо регулярний вираз зламався — сторінка без змін, а не порожня
}
add_filter( 'the_content', 'mais_price_geo_filter', 99 );

/* Без цін — не віддаємо сторінку з кешу браузера іншим країнам. */
add_action( 'template_redirect', function () {
	if ( is_page( MAIS_PRICE_SLUG ) ) {
		header( 'Cache-Control: private, no-cache, max-age=0' );
	}
}, 1 );

/* ---------- Шрифти теми: font-display:swap (PageSpeed «Відображення шрифту») ---------- */
function mais_font_display_swap( $css ) {
	return preg_replace_callback( '/@font-face\s*\{([^}]*)\}/i', function ( $m ) {
		return stripos( $m[1], 'font-display' ) === false ? '@font-face{font-display:swap;' . $m[1] . '}' : $m[0];
	}, $css );
}
add_filter( 'autoptimize_css_after_minify', 'mais_font_display_swap' );
add_filter( 'autoptimize_html_after_minify', 'mais_font_display_swap' );

/* ---------- 301-редиректи: дублікати гібридів і старі сторінки цін (замість плагіна Redirection) ---------- */
add_action( 'template_redirect', function () {
	$map = array(
		'/dms-sapfir/'                    => '/product/дмс-сапфір/',
		'/dms-krok/'                      => '/product/дмс-крок/',
		'/dms-orlan/'                     => '/product/дмс-орлан/',
		'/dms-4011-3-2/'                  => '/product/дмс-4011/',
		'/дмс-таллер/'                    => '/product/дмс-таллер/',
		'/дмс-форсаж/'                    => '/product/дмс-форсаж/',
		'/dms-domen/'                     => '/product/13057/',
		'/dms-3111/'                      => '/product/дмс-3111/',
		'/product/gibrid-kukurudzi-dms-prajm/' => '/product/дмс-сапфір/', // Прайм — лише залишки, сторінки немає
		'/ціна-насіння-кукурудзи-2027/'           => '/nasinnia-kukurudzy-tsina/',
		'/ціна-насіння-кукурудзи-на-новий-сезон/' => '/nasinnia-kukurudzy-tsina/',
		'/karta-urozhajnosti-gibridov-kukuruzy-kompanii-mais/' => '/technologiia-vyroshchuvannia/demonstratsijni-polya/',
	);
	$path = rawurldecode( strtok( $_SERVER['REQUEST_URI'], '?' ) );
	$path = '/' . trim( $path, '/' ) . '/';
	if ( isset( $map[ $path ] ) ) {
		wp_redirect( home_url( $map[ $path ] ), 301 );
		exit;
	}
}, 0 );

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
		'streetAddress'   => 'вул. Музейна, 11',
		'postalCode'      => '52502',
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

/* ==========================================================================
 * MAIS — один H1 на сторінці + опис (meta description) там, де його немає
 *  1) Тема виводить свій H1 у шапці (#pageheader), а сторінка має власний H1 у тексті.
 *     Якщо H1 більше одного: прихований H1 шапки → <div> (вигляд не змінюється),
 *     а решта зайвих H1 → <h2> (атрибути й інлайн-стилі зберігаються).
 *  2) Порожній опис Yoast заповнюється: гібриди — з hybrids/schema-hybrids.json,
 *     окремі сторінки — текстом нижче, решта — з перших речень тексту сторінки.
 *     Описи, заповнені в Yoast вручну, не змінюються.
 * Вставити в кінець functions.php (після блоку schema — потрібна mais_schema_data()).
 * ========================================================================== */

function mais_one_h1( $html ) {
	if ( ! is_string( $html ) || substr_count( $html, '<h1' ) < 2 ) {
		return $html;
	}
	$orig = $html;
	// 1. заголовок шапки теми прихований на сторінках з власним героєм (H1 зі шрифтом Mais Montserrat) → <div>
	if ( strpos( $html, "<h1 style=\"font-family:'Mais Montserrat'" ) !== false ) {
		$tag = '<h1 class="entry-title" itemprop="name">';
		$p   = strpos( $html, $tag );
		$e   = $p === false ? false : strpos( $html, '</h1>', $p );
		if ( $e !== false ) {
			$html = substr( $html, 0, $p ) . '<div class="entry-title" itemprop="name">' . substr( $html, $p + strlen( $tag ), $e - $p - strlen( $tag ) ) . '</div>' . substr( $html, $e + 5 );
		}
	}
	// 2. усі H1 після першого → H2 (без регулярних виразів по всій сторінці — лише пошук рядків)
	$out = '';
	$pos = 0;
	$n   = 0;
	while ( ( $p = strpos( $html, '<h1', $pos ) ) !== false ) {
		$c = substr( $html, $p + 3, 1 );
		if ( $c !== '>' && $c !== ' ' ) { // напр. <h10 — не наш випадок
			$out .= substr( $html, $pos, $p + 3 - $pos );
			$pos  = $p + 3;
			continue;
		}
		$e = strpos( $html, '</h1>', $p );
		if ( $e === false ) {
			break;
		}
		$out .= substr( $html, $pos, $p - $pos );
		$el   = substr( $html, $p, $e + 5 - $p );
		$out .= ++$n === 1 ? $el : '<h2' . substr( $el, 3, -5 ) . '</h2>';
		$pos  = $e + 5;
	}
	$out .= substr( $html, $pos );
	return ( $out !== '' && strlen( $out ) > strlen( $orig ) / 2 ) ? $out : $orig;
}
add_action( 'template_redirect', function () {
	if ( is_admin() || wp_doing_ajax() || is_feed() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
		return;
	}
	ob_start( 'mais_one_h1' );
}, 2 );

/* Описи для окремих сторінок (ключ — slug) */
function mais_manual_descriptions() {
	return array(
		'vyroshchuvannia-kukurudzy-pytannia' => 'Вирощування кукурудзи: 250+ відповідей агрономів Маїс — сівозміна, обробіток ґрунту, удобрення, гібриди, сівба й густота, бур\'яни, шкідники, хвороби, збирання.',
		'kalkuliator-zhyvlennia-kukurudzy'   => 'Калькулятор живлення кукурудзи: скільки азоту, фосфору, калію та води потрібно на запланований урожай. Безкоштовний розрахунок від агрономів Маїс.',
	);
}

function mais_fill_description( $desc ) {
	// опис лише з пробілів / &nbsp; (так було в ДМС Юніті) вважаємо порожнім
	if ( '' === preg_replace( '/[\s\x{00A0}]+/u', '', html_entity_decode( wp_strip_all_tags( (string) $desc ), ENT_QUOTES, 'UTF-8' ) ) ) {
		$desc = '';
	}
	// опис обірвався на «Ціна:» / «Ціна та консультація:» (ДМС Епос, Гільдія, 4011) — дописуємо телефон, як в інших гібридах
	if ( '' !== $desc && preg_match( '/(Ціна|консультація):\s*$/u', (string) $desc ) ) {
		return rtrim( (string) $desc ) . ' ☎ 0 800 30-22-15';
	}
	if ( '' !== $desc || ! is_singular() && ! is_tax() ) {
		return $desc;
	}
	$id = get_queried_object_id();
	// категорія товарів: опис із поля «Краткое описание (description)» у категорії, якщо його заповнено
	if ( is_tax( 'product_cat' ) ) {
		$m = trim( (string) get_term_meta( $id, 'description', true ) );
		if ( '' !== $m ) {
			return $m;
		}
	}
	// гібриди
	if ( function_exists( 'mais_schema_data' ) ) {
		$d = mais_schema_data();
		if ( ! empty( $d[ (string) $id ]['product']['description'] ) ) {
			return $d[ (string) $id ]['product']['description'];
		}
	}
	// вручну
	$obj  = get_queried_object();
	$slug = isset( $obj->post_name ) ? urldecode( $obj->post_name ) : ( isset( $obj->slug ) ? urldecode( $obj->slug ) : '' );
	$man  = mais_manual_descriptions();
	if ( isset( $man[ $slug ] ) ) {
		return $man[ $slug ];
	}
	// з тексту
	if ( is_tax() ) {
		$raw = term_description( $id );
	} else {
		$raw = has_excerpt( $id ) ? get_the_excerpt( $id ) : get_post_field( 'post_content', $id );
	}
	$txt = trim( preg_replace( '~\s+~u', ' ', html_entity_decode( wp_strip_all_tags( strip_shortcodes( (string) $raw ) ), ENT_QUOTES, 'UTF-8' ) ) );
	if ( mb_strlen( $txt ) < 50 ) {
		return $desc;
	}
	if ( mb_strlen( $txt ) > 155 ) {
		$txt = rtrim( mb_substr( $txt, 0, mb_strrpos( mb_substr( $txt, 0, 155 ), ' ' ) ), ' ,;:–-' ) . '…';
	}
	return $txt;
}
add_filter( 'wpseo_metadesc', 'mais_fill_description', 20 );
add_filter( 'wpseo_opengraph_desc', 'mais_fill_description', 20 );

/* Категорії товарів: другий <meta name="description"> (старий код mayak_description_product_cat) прибираємо —
 * опис дає Yoast, а якщо в Yoast порожньо — mais_fill_description (поле категорії або перші речення її тексту). */
if ( defined( 'WPSEO_VERSION' ) ) {
	remove_action( 'wp_head', 'mayak_description_product_cat', 1 );
}

/* Заголовок (title) каталогу: рік сезону змінюється сам (з липня — наступний рік) */
function mais_catalog_title( $title ) {
	if ( ! is_page( 'katalog-gibrydiv-kukurudzy' ) ) {
		return $title;
	}
	$season = (int) date( 'Y' ) + ( (int) date( 'n' ) >= 7 ? 1 : 0 );
	return 'Каталог гібридів кукурудзи ' . $season . ' — насіння від виробника Маїс';
}
add_filter( 'wpseo_title', 'mais_catalog_title', 20 );
add_filter( 'wpseo_opengraph_title', 'mais_catalog_title', 20 );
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
	$d  = function_exists( 'mais_schema_data' ) ? mais_schema_data() : array();
	$id = (int) $product_id;
	if ( ! isset( $d[ (string) $id ] ) && function_exists( 'pll_get_post' ) ) {
		$uk = pll_get_post( $id, 'uk' );
		if ( $uk ) {
			$id = (int) $uk;
		}
	}
	$p = isset( $d[ (string) $id ]['offer']['price'] ) ? (string) $d[ (string) $id ]['offer']['price'] : '';
	if ( preg_match( '/^\d+(\.\d+)?$/', $p ) ) {
		return $p;
	}
	$t = mais_price_table();                 // гібрида немає у файлі (Ліберті, Прайм) — ціна зі сторінки цін
	return empty( $t[ $id ]['p'] ) ? null : (string) reset( $t[ $id ]['p'] );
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

/* ==========================================================================
 * Кнопки «В кошик» на сторінці цін /nasinnia-kukurudzy-tsina/ — у кожній клітинці з ціною.
 * Ціна в кошику = ціна з цієї клітинки (свіжий врожай / врожай 2025 / 2024), береться з тексту самої сторінки
 * на сервері (не з посилання — підробити не можна). Врожай видно в кошику, в замовленні й у листі менеджеру.
 * Плагін Google for WooCommerce при натисканні сам надсилає в Google Ads add_to_cart з цією ціною.
 * Змінили ціну в таблиці сторінки — кошик одразу рахує нову, код чіпати не треба.
 * ========================================================================== */

function mais_crop_key( $c ) {
	return ( is_string( $c ) && preg_match( '/^(fresh|y\d{4})$/', $c ) ) ? $c : '';
}

/* id товару з посилання в таблиці: /product/<ярлик>/ або /product/<id>/ */
function mais_price_row_product( $href ) {
	if ( ! preg_match( '#/product/([^/?\#]+)#', rawurldecode( html_entity_decode( $href ) ), $m ) ) {
		return 0;
	}
	if ( ctype_digit( $m[1] ) ) {
		return (int) $m[1];
	}
	$p = get_page_by_path( $m[1], OBJECT, 'product' );
	return $p ? (int) $p->ID : 0;
}

/* Таблиця цін зі сторінки: [id товару => ['name'=>…, 'p'=>[врожай=>ціна], 'l'=>[врожай=>підпис]]] */
function mais_price_table() {
	static $t = null;
	if ( null !== $t ) {
		return $t;
	}
	$t    = array();
	$page = get_page_by_path( MAIS_PRICE_SLUG );
	if ( ! $page ) {
		return $t;
	}
	$key = 'mais_pt_' . md5( $page->post_modified . $page->ID );
	$c   = get_transient( $key );
	if ( is_array( $c ) ) {
		return $t = $c;
	}
	$html = (string) $page->post_content;
	if ( strpos( $html, '<tr data-n' ) === false ) {
		$html = do_shortcode( $html );
	}
	preg_match_all( '#<tr data-n.*?</tr>#su', $html, $rows );
	foreach ( $rows[0] as $r ) {
		if ( ! preg_match( '#<td class="mp-n"><a href="([^"]+)"[^>]*>([^<]+)</a>#u', $r, $a ) ) {
			continue;
		}
		$id = mais_price_row_product( $a[1] );
		if ( ! $id ) {
			continue;
		}
		$t[ $id ] = array( 'name' => trim( html_entity_decode( $a[2] ) ), 'p' => array(), 'l' => array() );
		preg_match_all( '#data-c="(\w+)"\s+data-l="([^"]*)"><span class="mp-p">([^<]*)</span>#u', $r, $cells, PREG_SET_ORDER );
		foreach ( $cells as $x ) {
			$v = (int) preg_replace( '/\D/', '', html_entity_decode( $x[3] ) );
			if ( $v > 0 && mais_crop_key( $x[1] ) ) {
				$t[ $id ]['p'][ $x[1] ] = $v;
				$t[ $id ]['l'][ $x[1] ] = html_entity_decode( $x[2] );
			}
		}
	}
	set_transient( $key, $t, DAY_IN_SECONDS );
	return $t;
}

function mais_price_table_row( $product_id ) {
	$t  = mais_price_table();
	$id = (int) $product_id;
	if ( ! isset( $t[ $id ] ) && function_exists( 'pll_get_post' ) ) {
		$id = (int) pll_get_post( $id, 'uk' );
	}
	return isset( $t[ $id ] ) ? $t[ $id ] : null;
}

/* 1) Кнопки в таблиці (лише тим, кому показуються ціни — інші й так бачать «за запитом») */
add_filter( 'the_content', function ( $html ) {
	if ( ! is_page( MAIS_PRICE_SLUG ) || ! function_exists( 'wc_get_cart_url' ) || strpos( $html, 'class="mp-p"' ) === false ) {
		return $html;
	}
	$base = get_permalink();
	$out  = preg_replace_callback( '#<tr data-n.*?</tr>#su', function ( $m ) use ( $base ) {
		$r = $m[0];
		if ( ! preg_match( '#<td class="mp-n"><a href="([^"]+)"[^>]*>([^<]+)</a>#u', $r, $a ) ) {
			return $r;
		}
		$id = mais_price_row_product( $a[1] );
		if ( ! $id || ! get_post( $id ) ) {
			return $r;
		}
		$name = esc_attr( trim( html_entity_decode( $a[2] ) ) );
		return preg_replace_callback( '#(data-c="(\w+)"[^>]*>)(<span class="mp-p">([^<]*)</span>)#u', function ( $c ) use ( $id, $name, $base ) {
			$crop  = mais_crop_key( $c[2] );
			$price = (int) preg_replace( '/\D/', '', html_entity_decode( $c[4] ) );
			if ( ! $crop || $price <= 0 ) {
				return $c[0];
			}
			$url = add_query_arg( array( 'add-to-cart' => $id, 'mais_crop' => $crop ), $base );
			return $c[1] . $c[3] . '<a class="mp-cart add_to_cart_button" rel="nofollow" href="' . esc_url( $url ) . '" data-product_id="' . $id . '" data-quantity="1" data-price="' . $price . '" data-name="' . $name . '" aria-label="' . $name . ' — додати в кошик">В кошик</a>';
		}, $r );
	}, $html );
	if ( ! $out ) {
		return $html;
	}
	/* ціна для події Google Ads: плагін GLA бере її з glaGtagData.products, а там на цій сторінці порожньо */
	$out .= '<script>document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".mp-cart");if(b&&window.glaGtagData){glaGtagData.products=glaGtagData.products||{};glaGtagData.products[b.dataset.product_id]={name:b.dataset.name,price:+b.dataset.price}}},true);</script>';
	$out .= '<style>.mp-cart{display:inline-block;margin:6px 0 0 8px;padding:5px 12px;border-radius:20px;background:#0b3b29;color:#fff!important;font:700 13px/1.2 Verdana,Arial,sans-serif;text-decoration:none!important;white-space:nowrap;transition:transform .15s,background .15s}.mp-cart:before{content:"";display:inline-block;width:14px;height:14px;margin:-2px 6px 0 0;vertical-align:middle;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22%3E%3Cpath d=%22M1 2.5h3.2l.8 3h16.3l-2.4 9.2H7.2l.5 2h11.6v2H6.2L2.7 4.5H1z%22/%3E%3Ccircle cx=%228.5%22 cy=%2221%22 r=%221.8%22/%3E%3Ccircle cx=%2217.5%22 cy=%2221%22 r=%221.8%22/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22%3E%3Cpath d=%22M1 2.5h3.2l.8 3h16.3l-2.4 9.2H7.2l.5 2h11.6v2H6.2L2.7 4.5H1z%22/%3E%3Ccircle cx=%228.5%22 cy=%2221%22 r=%221.8%22/%3E%3Ccircle cx=%2217.5%22 cy=%2221%22 r=%221.8%22/%3E%3C/svg%3E") center/contain no-repeat}.mp-cart:hover{background:#145c41;transform:translateY(-1px)}</style>';
	return $out;
}, 100 );

/* 2) Яка ціна і який врожай потрапляють у кошик */
add_filter( 'woocommerce_add_cart_item_data', function ( $data, $product_id ) {
	$row = mais_price_table_row( $product_id );
	if ( ! $row || empty( $row['p'] ) ) {
		return $data;
	}
	$crop = isset( $_REQUEST['mais_crop'] ) ? mais_crop_key( wp_unslash( $_REQUEST['mais_crop'] ) ) : '';
	if ( '' === $crop ) {                    // зі сторінки гібрида: врожай, чия ціна збігається з ціною товару
		$wp = wc_get_product( $product_id );
		$pr = $wp ? (int) $wp->get_price() : 0;
		$f  = array_search( $pr, $row['p'], true );
		$crop = false === $f ? '' : $f;
	}
	if ( '' !== $crop && isset( $row['p'][ $crop ] ) ) {
		$data['mais_crop']  = $crop;
		$data['mais_label'] = $row['l'][ $crop ];
		$data['mais_price'] = $row['p'][ $crop ];
	}
	return $data;
}, 10, 2 );

add_filter( 'woocommerce_add_to_cart_validation', function ( $ok, $product_id ) {
	if ( empty( $_REQUEST['mais_crop'] ) ) {
		return $ok;
	}
	$crop = mais_crop_key( wp_unslash( $_REQUEST['mais_crop'] ) );
	$row  = mais_price_table_row( $product_id );
	if ( ! $crop || ! $row || ! isset( $row['p'][ $crop ] ) ) {
		wc_add_notice( 'Цього врожаю гібрида зараз немає в продажу — зателефонуйте 0 800 30-22-15.', 'error' );
		return false;
	}
	return $ok;
}, 10, 2 );

add_action( 'woocommerce_before_calculate_totals', function ( $cart ) {
	foreach ( $cart->get_cart() as $item ) {
		if ( ! empty( $item['mais_price'] ) ) {
			$item['data']->set_price( $item['mais_price'] );
		}
	}
}, 20 );

add_filter( 'woocommerce_get_item_data', function ( $out, $item ) {
	if ( ! empty( $item['mais_label'] ) ) {
		$out[] = array( 'name' => 'Врожай', 'value' => $item['mais_label'] );
	}
	return $out;
}, 10, 2 );

add_action( 'woocommerce_checkout_create_order_line_item', function ( $line, $key, $item ) {
	if ( ! empty( $item['mais_label'] ) ) {
		$line->add_meta_data( 'Врожай', $item['mais_label'] );
	}
}, 10, 3 );

/* Після «В кошик» зі сторінки цін — одразу в кошик */
add_filter( 'woocommerce_add_to_cart_redirect', function ( $url ) {
	return isset( $_REQUEST['mais_crop'] ) ? wc_get_cart_url() : $url;
} );
